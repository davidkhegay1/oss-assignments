import numpy as np
import matplotlib.pyplot as plt
from sklearn import (datasets, svm, metrics, pipeline, preprocessing)
from matplotlib.lines import Line2D # For the custom legend
from urllib.request import urlopen     # For downloading the dataset from the official website

def load_wdbc_data(filename):
    class WDBCData:
        data          = [] # Shape: (569, 30)
        target        = [] # Shape: (569, )
        target_names  = ['malignant', 'benign']
        feature_names = ['mean radius', 'mean texture', 'mean perimeter', 'mean area', 'mean smoothness', 'mean compactness', 'mean concavity', 'mean concave points', 'mean symmetry', 'mean fractal dimension',
                         'radius error', 'texture error', 'perimeter error', 'area error', 'smoothness error', 'compactness error', 'concavity error', 'concave points error', 'symmetry error', 'fractal dimension error',
                         'worst radius', 'worst texture', 'worst perimeter', 'worst area', 'worst smoothness', 'worst compactness', 'worst concavity', 'worst concave points', 'worst symmetry', 'worst fractal dimension']
    wdbc = WDBCData()
    if filename.startswith('http'):                               # A web address: download the file
        with urlopen(filename, timeout=10) as f:
            lines = f.read().decode('utf-8').splitlines()
    else:                                                         # A local file: read it from the disk
        with open(filename) as f:
            lines = f.readlines()
    for line in lines:
        if line.strip() == '':                                    # Skip an empty line (if any)
            continue
        items = line.split(',')
        wdbc.target.append(0 if items[1] == 'M' else 1)        # 0 for malignant (M), 1 for benign (B)
        wdbc.data.append([float(item) for item in items[2:]])  # 30 attributes as floating-point numbers
    wdbc.data = np.array(wdbc.data)
    return wdbc

if __name__ == '__main__':
    # Load a dataset from the official UCI website (or the given local copy if downloading fails)
    url = 'https://archive.ics.uci.edu/ml/machine-learning-databases/breast-cancer-wisconsin/wdbc.data'
    try:
        wdbc = load_wdbc_data(url)
        print(f'Loaded {len(wdbc.data)} samples from {url}')
    except Exception as ex:
        print(f'Cannot download the dataset (message: {ex})')
        wdbc = load_wdbc_data('data/wdbc.data')
        print(f'Loaded {len(wdbc.data)} samples from data/wdbc.data instead')

    # Train a model
    #   The 30 features have very different scales (e.g. 'mean area' ~ 1000 vs. 'mean smoothness' ~ 0.1),
    #   so the SVM's distances were dominated by the large-valued features.
    #   StandardScaler rescales every feature to mean 0 and standard deviation 1 before the SVM sees it.
    model = pipeline.make_pipeline(preprocessing.StandardScaler(), svm.SVC())
    model.fit(wdbc.data, wdbc.target)

    # Test the model
    predict = model.predict(wdbc.data)
    accuracy = metrics.balanced_accuracy_score(wdbc.target, predict)

    # Visualize the confusion matrix
    conf_matx = metrics.confusion_matrix(wdbc.target, predict)
    conf_disp = metrics.ConfusionMatrixDisplay(conf_matx, display_labels=wdbc.target_names)
    conf_disp.plot()
    plt.savefig('wdbc_classification_matrix.png', dpi=150)

    # Visualize testing results
    cmap = np.array([(1, 0, 0), (0, 1, 0)])
    clabel = [Line2D([0], [0], marker='o', lw=0, label=wdbc.target_names[i], color=cmap[i]) for i in range(len(cmap))]
    for (x, y) in [(0, 1)]: # Not mandatory, but try [(i, i+1) for i in range(0, 30, 2)]
        plt.figure()
        plt.title(f'My Classifier (Accuracy: {accuracy:.3f})')
        plt.scatter(wdbc.data[:,x], wdbc.data[:,y], c=cmap[wdbc.target], edgecolors=cmap[predict])
        plt.xlabel(wdbc.feature_names[x])
        plt.ylabel(wdbc.feature_names[y])
        plt.legend(handles=clabel, framealpha=0.5)
        plt.savefig('wdbc_classification_scatter.png', dpi=150)
    plt.show()
