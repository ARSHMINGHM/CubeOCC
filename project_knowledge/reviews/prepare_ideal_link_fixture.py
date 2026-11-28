"""Prepare fresh sender-to-RTL fixtures and an exact UART scoreboard."""
import json
from pathlib import Path
from run_software_validation import load

ROOT=Path(__file__).resolve().parents[2];HERE=Path(__file__).resolve().parent

def main():
    enc=load('ideal_encoder','sender/cubeocc_sender_gui.py')
    mapper=load('ideal_mapper','sender/cubeocc_frame_mapper.py')
    fixture=HERE/'ideal_link_fixture';fixture.mkdir(exist_ok=True)
    files=[];words=[];kinds=[];transfers=[]
    for slug in ('no_ecc','hamming_15_11'):
        mode=next(m for m in enc.ECC_MODES if m.slug==slug)
        bits,meta=enc.encode_bits(enc.bytes_to_bits(b'CUBE'),mode)
        binary=fixture/(slug+'.bin')
        binary.write_bytes(bytes(sum((bits[i+j] if i+j<len(bits) else 0)<<(7-j)
            for j in range(8)) for i in range(0,len(bits),8)))
        metadata=binary.with_suffix('.json');metadata.write_text(json.dumps(meta))
        frames,_=mapper.write_frames(binary,metadata,fixture/slug,8,8,(0,1))
        first=len(files)
        for frame in map(json.loads,frames.read_text().splitlines()):
            cells=frame['cells'];mem=fixture/(slug+'_'+str(frame['index'])+'.mem')
            mem.write_text(''.join(f'{255*int(cells[(y//15)*8+x//20]):02x}\n'
                                  for y in range(120) for x in range(160)))
            files.append(mem.as_posix());words.append(sum(int(b)<<i for i,b in enumerate(cells)))
            kinds.append({'START':1,'DATA':2,'END':3}[frame['type']])
        transfers.append(dict(mode=slug,first_frame=first,frames=len(files)-first,
                              metadata=meta,original_hex=b'CUBE'.hex()))
    (fixture/'frame_list.txt').write_text('\n'.join(files)+'\n')
    (fixture/'expected_words.mem').write_text(''.join(f'{w:016x}\n' for w in words))
    (fixture/'expected_kinds.mem').write_text(''.join(f'{k:x}\n' for k in kinds))
    (fixture/'transfers.json').write_text(json.dumps(transfers,indent=2))
    text=(ROOT/'tb/cubeocc_uart_image_chain_tb.sv').read_text()
    text=text.replace('module cubeocc_uart_image_chain_tb;','module ideal_file_link_tb;')
    text=text.replace('FRAME_COUNT = 13','FRAME_COUNT = '+str(len(files)))
    start=text.index('    function automatic [63:0] expected_word')
    end=text.index('    task automatic receive_byte',start)
    text=text[:start]+'''    logic [63:0] expected_words [0:FRAME_COUNT-1];
    logic [2:0] expected_kinds [0:FRAME_COUNT-1];
    integer decoded_file;
    function automatic [63:0] expected_word(input integer index);expected_word=expected_words[index];endfunction
    function automatic [2:0] expected_kind(input integer index);expected_kind=expected_kinds[index];endfunction
'''+text[end:]
    text=text.replace('"sim/dual_classifier_top_smoke/frame_list.txt"','"'+(fixture/'frame_list.txt').as_posix()+'"')
    setup=''.join(f'        $readmemh("{(fixture/name).as_posix()}",{target});\n'
        for name,target in [('expected_words.mem','expected_words'),('expected_kinds.mem','expected_kinds')])
    text=text.replace('        list_file = $fopen(',setup+'        decoded_file=$fopen("decoded_words.csv","w");\n        list_file = $fopen(')
    text=text.replace('            receive_and_check_packet(frame_index);',
        '            receive_and_check_packet(frame_index);\n            $fwrite(decoded_file,"%0d,%0d,%016h\\n",frame_index,packet[5],decoded_word);')
    text=text.replace('$display("UART_IMAGE_CHAIN_RESULT frames=13 packets=13 mismatches=%0d", failures);',
        '$fclose(decoded_file);\n        $display("IDEAL_FILE_LINK_RESULT frames=6 packets=6 mismatches=%0d", failures);')
    (HERE/'rtl_tests/ideal_file_link_tb.sv').write_text(text)
    print('Prepared 6 fresh sender optical frames, two independent transfers.')

if __name__=='__main__':main()
