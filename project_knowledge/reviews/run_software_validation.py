"""Deterministic sender/ECC/mapping checks; separate from known-bug probes."""
import ast, importlib.util, itertools, json, random, sys, tempfile, time
from pathlib import Path

ROOT=Path(__file__).resolve().parents[2]
HERE=Path(__file__).resolve().parent
def load(name,rel):
    spec=importlib.util.spec_from_file_location(name,ROOT/rel)
    mod=importlib.util.module_from_spec(spec);sys.modules[name]=mod;spec.loader.exec_module(mod);return mod

def main():
    enc=load('validation_encoder','sender/cubeocc_sender_gui.py')
    mapper=load('validation_mapper','sender/cubeocc_frame_mapper.py')
    check=load('validation_mapping','sender/Testing/check_frame_mapping.py')
    rng=random.Random(20261123);results=[]
    def record(name,fn):
        start=time.monotonic()
        try:detail=fn();status='PASS'
        except Exception as exc:detail=repr(exc);status='FAIL'
        results.append(dict(name=name,status=status,detail=detail,seconds=round(time.monotonic()-start,3)))
        print(name,status,detail,flush=True)
        (HERE/'software_validation_results.json').write_text(json.dumps(results,indent=2),encoding='utf-8')
    def syntax():
        files=[p for folder in ('sender','dataset','camera_sim') for p in (ROOT/folder).rglob('*.py')]
        for p in files:ast.parse(p.read_text(encoding='utf-8-sig'),filename=str(p))
        return {'files':len(files),'scope':'syntax only'}
    record('Python syntax',syntax)
    def decode(cw,n):
        base=n-1 if n in (8,16,32) else n
        syndrome=0
        for pos,bit in enumerate(cw[:base],1):
            if bit:syndrome^=pos
        corrected=list(cw)
        if syndrome:corrected[syndrome-1]^=1
        return [corrected[p-1] for p in range(1,base+1) if p&(p-1)]
    def hamming():
        words=flips=0
        for mode in enc.ECC_MODES:
            if mode.scheme!='hamming':continue
            values=range(1<<mode.k) if mode.k<=11 else [rng.randrange(1<<mode.k) for _ in range(2048)]
            for value in values:
                bits=[(value>>s)&1 for s in range(mode.k-1,-1,-1)]
                cw=enc.encode_hamming_block(bits,mode)
                assert decode(cw,mode.n)==bits
                base=mode.n-1 if mode.extended else mode.n
                assert not any(sum(cw[p-1] for p in range(1,base+1) if p&parity)%2 for parity in (1,2,4,8,16) if parity<=base)
                if mode.extended:assert sum(cw)%2==0
                for i in range(mode.n):
                    bad=cw.copy();bad[i]^=1
                    assert decode(bad,mode.n)==bits,(mode.slug,value,i)
                    flips+=1
                words+=1
        return {'codewords':words,'single_bit_error_corrections':flips,'decoder':'independent parity-position decoder; not production checker'}
    record('All Hamming modes and single-bit injection',hamming)
    def bch():
        # Independent polynomial-basis GF arithmetic and root evaluation.
        def mul(a,b,m,primitive):
            result=0
            while b:
                if b&1:result^=a
                b>>=1;a<<=1
                if a&(1<<m):a^=primitive
            return result
        total=0;minimum={}
        for mode in enc.ECC_MODES:
            if mode.scheme!='bch':continue
            m=4 if mode.n==15 else 5;primitive=0b10011 if m==4 else 0b100101
            values=range(1<<mode.k) if mode.k<=11 else [0,*[1<<i for i in range(mode.k)],*[rng.randrange(1<<mode.k) for _ in range(512)]]
            weights=[]
            for value in values:
                bits=[(value>>s)&1 for s in range(mode.k-1,-1,-1)]
                cw=enc.encode_bch_block(bits,mode)
                assert cw[:mode.k]==bits
                for exponent in range(1,mode.dmin):
                    alpha=1
                    for _ in range(exponent):alpha=mul(alpha,2,m,primitive)
                    acc=0
                    for bit in cw:acc=mul(acc,alpha,m,primitive)^bit
                    assert acc==0,(mode.slug,value,exponent)
                if value:weights.append(sum(cw))
                total+=1
            if mode.k<=11:
                minimum[mode.slug]=min(weights)
                assert min(weights)>=mode.dmin
        return {'codewords':total,'exhaustive_minimum_distance':minimum,'larger_modes':'512 random messages plus zero and basis vectors; root checks only, not decoder'}
    record('All BCH modes independent GF root and distance checks',bch)
    def streams():
        cases=0
        with tempfile.TemporaryDirectory(prefix='software_',dir=HERE) as tmp:
            tmp=Path(tmp)
            for length in (0,1,2,7,8,11,26,59,60,177,256):
                data=bytes(rng.randrange(256) for _ in range(length))
                for mode in enc.ECC_MODES:
                    path=tmp/'bits.bin'
                    meta=(enc.write_no_ecc_stream(data,path,False,'bin') if mode.scheme=='none' else enc.write_ecc_stream(data,mode,path,False,'bin'))
                    reference,expected_meta=enc.encode_bits(enc.bytes_to_bits(data),mode)
                    actual=enc.bytes_to_bits(path.read_bytes())[:meta['output_bits']]
                    assert actual==reference,(length,mode.slug)
                    assert all(meta[k]==v for k,v in expected_meta.items())
                    metadata=tmp/'bits.json';metadata.write_text(json.dumps(meta))
                    for symbol,sync,seq in [('grayscale','clk',0),('rgb','clk',0),('grayscale','sequence',4),('rgb','clk_sequence',4)]:
                        frames,manifest=mapper.write_frames(path,metadata,tmp/'frames',8,8,(0,1),symbol,sync,seq)
                        ok,message=check.check_mapping(path,frames,manifest)
                        assert ok,(length,mode.slug,symbol,sync,message)
                        cases+=1
        return {'ECC_lengths':11*12,'mapping_roundtrips':cases,'variants':'V1 grayscale CLK plus experimental RGB/sequence; no camera channel'}
    record('Streaming encoder and frame mapping boundaries',streams)
    return int(any(r['status']=='FAIL' for r in results))
if __name__=='__main__':raise SystemExit(main())
