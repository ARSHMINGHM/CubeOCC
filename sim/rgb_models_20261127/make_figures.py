"""Render saved RGB experiment results; does not train or select a model."""
import csv
import json
from pathlib import Path

import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import numpy as np

BASE = Path(__file__).resolve().parent
selection = json.loads((BASE/'selection/frozen_selection.json').read_text())
evaluation = json.loads((BASE/'evaluation/metrics.json').read_text())
families = ['threshold', 'svm_bits', 'svm_8class']
titles = ['Three thresholds', 'Three bit SVMs', '8-class SVM']
colors = ['#b76b35', '#5075b6', '#24856e']
figures = BASE/'figures'
figures.mkdir(exist_ok=True)

folds = list(csv.DictReader((BASE/'selection/folds.csv').open()))
groups = selection['development_groups']
labels = ['Baseline', 'Near', 'Dark room', 'Screen 40', 'Defocus']
fig, ax = plt.subplots(figsize=(10, 4.7), constrained_layout=True)
for j, family in enumerate(families):
    candidate = selection['winners'][family]['config']['candidate_id']
    lookup = {r['validation_group']: int(r['symbol_errors']) for r in folds if r['candidate_id'] == candidate}
    counts = [lookup[g] for g in groups]
    ax.bar(np.arange(len(groups))+(j-1)*.25, counts, .24, label=titles[j], color=colors[j])
ax.set_xticks(np.arange(len(groups)), labels)
ax.set_ylabel('Symbol errors / 236 cells in excluded group')
ax.set_title('Development: leave-one-capture-group-out predictions')
ax.grid(axis='y', alpha=.2)
ax.set_axisbelow(True)
ax.legend(frameon=False)
fig.savefig(figures/'development_group_errors.png', dpi=170)
plt.close(fig)

family = selection['preferred_svm_family']
matrices = [selection['winners'][family]['OOF']['confusion_matrix'],
            evaluation['models'][family]['confusion_matrix']]
fig, axes = plt.subplots(1, 2, figsize=(10, 4.8), constrained_layout=True)
for ax, matrix, title in zip(axes, matrices, ['Development OOF: 9 / 1180 errors', 'Heldout: 0 / 472 errors']):
    matrix = np.array(matrix)
    ax.imshow(matrix, cmap='Blues', vmin=0, vmax=max(matrix.max(), 1))
    for r in range(8):
        for c in range(8):
            ax.text(c, r, str(matrix[r, c]), ha='center', va='center', fontsize=8,
                    color='white' if matrix[r, c] > matrix.max()*.5 else 'black')
    ax.set_xticks(range(8))
    ax.set_yticks(range(8))
    ax.set_xlabel('Predicted RGB symbol')
    ax.set_ylabel('Reviewed sender symbol')
    ax.set_title(title, fontsize=11)
fig.suptitle('Frozen model: linear 8-class SVM, raw RGB means, C=0.1')
fig.savefig(figures/'svm_confusion_matrices.png', dpi=170)
plt.close(fig)
print('Saved', figures)
