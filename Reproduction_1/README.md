# Paper 1: Reproduction of AMDDLmodel

**Paper:** Aamir et al., "AMDDLmodel: Android smartphones malware detection using deep learning model", PLOS ONE 19(1): e0296722, 2024. https://doi.org/10.1371/journal.pone.0296722

**Authors' code:** https://github.com/iamshaf/malware_detection

## Experiments
- **A, authors' code:** a three-layer dense network (215-100-1) with RMSprop, trained for 5 epochs, with compatibility fixes and logging. As in the original, the test set is also used for validation.
- **B, our CNN:** our implementation of the CNN described in the paper, which is not in the authors' repository. Trained for 15 epochs.

## Dataset
Drebin-215 has 15,036 apps (9,476 benign, 5,560 malware) and 215 features. After removing rows containing `?`, 15,031 remain (12,024 train, 3,007 test).

Original listing: https://www.kaggle.com/datasets/shashwatwork/android-malware-dataset-for-machine-learning
The notebook downloads a third-party GitHub mirror of this file.

## Results (%)
| Metric | Paper | Authors' saved output | Our A | Our B |
|---|---|---|---|---|
| Accuracy | 99.92 | 99.20 | 98.50 | 98.94 |
| Precision | 98.61 | 98.61 | 96.82 | 98.33 |
| Recall | 99.16 | 99.16 | 99.07 | 98.70 |
| F1-score | 98.88 | 98.89 | 97.93 | 98.52 |

Test loss: A 0.046, B 0.049. Final training accuracy: A 99.27%, B 99.44%.

## Explanation of gaps

### 1. Reported accuracy
The paper reports 99.92%, but the authors' saved output shows 99.20% on test data. In that output, 99.92% appears as a training accuracy. The paper's confusion matrix (1919, 11, 11, 1066) gives 99.27%.

### 2. Model
The paper describes a CNN with image inputs, trained for 30 epochs. The released code is a dense network trained for 5 epochs on the 215 features. Its precision, recall and F1-score match the paper to within 0.01 points.

### 3. Missing details
The paper is unclear about the CNN's input, padding, pooling and dense layers. For experiment B we assumed a 1D convolution over the 215 features, "same" padding, max pooling after every second convolution, one 128-unit LeakyReLU layer, Adam, a batch size of 32 and 10% of the training data for validation. We did not convert the data into images.

### 4. Evaluation
The authors used the test set for validation. Their confusion matrix call also passes predicted and true labels in reverse order.

### 5. Overfitting
Fig. 7 of the paper shows validation loss rising while training loss falls.

### 6. Our accuracy
A is 1.42 points and B is 0.98 points below the reported 99.92%. Neither run supports that figure as a test accuracy. 99.92% is also the highest accuracy possible on the training data: 10 of the 12,024 training apps have exactly the same 215 features as an app of the other class, so at least 10 must be misclassified.

### 7. Our A against the authors' output
A made 45 errors on 3,007 test apps (35 false positives, 10 false negatives), compared with 24 (15 and 9) in the authors' output. The gap is mainly in false positives, which lowers precision. We also re-ran the authors' network 10 times on a CPU:

- On our split, with five different seeds, it made 23 to 27 errors after 5 epochs (99.10–99.24% accuracy). The same code, split and seed made 26 errors on a CPU and 45 in our GPU run, so the environment alone can change the result.
- On five other random splits it made 36 to 54 errors (98.20–98.80%). The authors did not fix the split, so their test set differs from ours.
- Training for 30 epochs gave 98.67–99.40% test accuracy. No run reached 99.92%.

The gap between our 45 errors and the authors' 24 is therefore within the spread seen between runs and splits.

The authors' logged run starts at 99.92% training accuracy in epoch 1, the highest possible on this data (item 6), while a new model starts at 96.40% in our log. This suggests their model had already been trained before the logged run, although we cannot confirm it.

### 8. Our CNN
B made 32 errors (18 false positives, 14 false negatives). It did better than A on accuracy, precision and F1-score, and slightly worse on recall. This is one run of each, with different epochs and training set sizes, so it does not show that CNNs are better for this data.

### 9. Loss
The paper's loss of 0.08 equals 100 minus its accuracy (its Table 2 follows this for every method), so we do not compare it with our cross-entropy loss.

### 10. Test apps already seen in training
Drebin-215 has only 7,256 distinct feature rows among its 15,031 apps. In our split, 1,891 of the 3,007 test apps (62.9%) have exactly the same 215 features as at least one training app.

| Test apps | Number | A accuracy (%) | B accuracy (%) |
|---|---|---|---|
| Features also in training | 1,891 | 99.63 | 99.89 |
| Features not in training | 1,116 | 96.59 | 97.31 |

The reported accuracies therefore mix recognising repeated feature rows with handling new ones.