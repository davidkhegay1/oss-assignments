# Open Source Software: Assignments

David Khegay (데이비드), student ID 25102748

Each folder holds one assignment: the Python source plus its output (a markdown report or the generated figures).

| Assignment | Folder | Output |
| --- | --- | --- |
| COVID-19 statistics by region | [`covid19_statistics`](covid19_statistics) | [report](covid19_statistics/covid19_statistics.md) |
| Class score analysis | [`class_score_analysis`](class_score_analysis) | [report](class_score_analysis/class_score_analysis.md) |
| Turtle Runaway (game) | [`turtle_runaway`](turtle_runaway) | [README with screenshots](turtle_runaway/README.md) |
| Class score plot | [`class_score_plot`](class_score_plot) | scatter plot and histogram |
| Class score prediction (least squares) | [`class_score_predict`](class_score_predict) | fitted line |
| Multivariate optimization (gradient descent vs. SciPy) | [`multivar_optimization`](multivar_optimization) | Rosenbrock path plot |
| WDBC classification (SVM) | [`wdbc_classification`](wdbc_classification) | confusion matrix and scatter plot |
| WDBC classification with cross-validation | [`wdbc_classification_cv`](wdbc_classification_cv) | test accuracy 0.981 |
| Object detection (YOLOv5 in Google Colab) | [`object_detection`](object_detection) | detection screenshots |

## Results at a glance

### Turtle Runaway
![Turtle Runaway](turtle_runaway/turtle_runaway.png)

### Class score plot
![Scatter](class_score_plot/class_score_scatter.png)
![Histogram](class_score_plot/class_score_hist.png)

### Class score prediction
![Prediction](class_score_predict/class_score_predict.png)

### Multivariate optimization
![Optimization](multivar_optimization/multivar_optimization.png)

### WDBC classification
![Scatter](wdbc_classification/wdbc_classification_scatter.png)
![Confusion matrix](wdbc_classification/wdbc_classification_matrix.png)

### WDBC classification with cross-validation
![CV result](wdbc_classification_cv/wdbc_classification_cv.png)

### Object detection
![Bus](object_detection/bus.png)
![Backroom](object_detection/backroom.png)
![Cell phones](object_detection/cellcamerafail.png)

## Running

Python 3 with `numpy`, `matplotlib`, `scipy` and `scikit-learn`. Run each script from inside its own
folder (for example `cd class_score_plot` then `python class_score_plot.py`): the class-score folders
carry their own copy of `data/class_score_kr.csv` and `data/class_score_en.csv`.
