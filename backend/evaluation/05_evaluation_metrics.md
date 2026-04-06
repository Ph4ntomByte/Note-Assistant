# Evaluation Metrics in Machine Learning

## Why Evaluation Matters

A model that performs well on training data but poorly on new data is useless in practice. Evaluation metrics provide objective, quantitative measures of how well a model performs on held-out data that was not used during training. Choosing the right metrics depends on the task and on what kinds of errors matter most in the application.

## Classification Metrics

In a binary classification problem, there are four possible outcomes for each prediction. A true positive is a case where the model predicted positive and the true label is positive. A true negative is a case where the model predicted negative and the true label is negative. A false positive is a case where the model predicted positive but the true label is negative. A false negative is a case where the model predicted negative but the true label is positive.

Accuracy is the fraction of all predictions that are correct. It is easy to understand but misleading on imbalanced datasets. If 95 percent of examples belong to the negative class, a model that always predicts negative achieves 95 percent accuracy while being completely useless.

Precision measures, among all the cases the model predicted to be positive, what fraction actually are positive. High precision means the model rarely raises false alarms. Precision is important when the cost of a false positive is high, for example in spam detection where flagging a legitimate email as spam is a significant error.

Recall measures, among all the cases that are actually positive, what fraction the model correctly identified. High recall means the model rarely misses a positive case. Recall is important when the cost of a false negative is high, for example in medical diagnosis where missing a disease is dangerous.

The F1 score is the harmonic mean of precision and recall. It balances both metrics into a single number. The harmonic mean penalises extreme imbalances between precision and recall, so a model with very high precision but very low recall will have a low F1 score.

## Retrieval Metrics

In information retrieval, the goal is to return a ranked list of results for a query, with the most relevant results appearing first.

Precision at k, written as P@k, measures the fraction of the top k retrieved results that are relevant. For example, if 3 out of the top 5 retrieved results are relevant, P@5 is 0.6. This metric does not account for the position of relevant items within the top k results.

Mean Reciprocal Rank measures how high the first relevant result is ranked. For each query, the reciprocal rank is one divided by the rank of the first relevant result. If the first relevant result is at position 1, the reciprocal rank is 1.0. If it is at position 3, the reciprocal rank is 0.33. The mean reciprocal rank is the average of reciprocal ranks across all queries.

Average Precision for a single query is computed by calculating the precision at each position where a relevant document is found, and averaging those precision values. Mean Average Precision is the mean of the average precision values across all queries. It accounts for both whether relevant documents were retrieved and how highly they were ranked.

Recall at k measures what fraction of all relevant documents for a query appear within the top k results. In cases where there is only one relevant document per query, recall at k is equivalent to precision at k.

## Regression Metrics

Mean Absolute Error is the average of the absolute differences between predictions and true values. It is easy to interpret because it is in the same units as the target variable. A mean absolute error of 5 means predictions are off by 5 units on average.

Mean Squared Error is the average of the squared differences between predictions and true values. Squaring the errors penalises large errors more heavily than small ones. It is used when large errors are particularly undesirable. The square root of the mean squared error, called Root Mean Squared Error, restores the original units.

The R-squared score, also called the coefficient of determination, measures how much of the variance in the target variable is explained by the model. A score of one means the model explains all the variance. A score of zero means the model does no better than predicting the mean. Negative scores are possible and indicate the model performs worse than predicting the mean.

## Cross-Validation

Cross-validation is a technique for estimating how well a model will generalise to unseen data. Instead of using a single train-test split, the data is divided into k equal-sized folds. The model is trained k times, each time using a different fold as the test set and the remaining folds as the training set. The evaluation metric is averaged across all k runs.

K-fold cross-validation provides a more reliable estimate of generalisation performance than a single train-test split, especially when the dataset is small. It also uses all of the data for both training and evaluation, which is important when labelled data is scarce.

## The Bias-Variance Tradeoff

Bias refers to the error introduced by approximating a complex real-world problem with a simplified model. A model with high bias is too simple and underfits the data, performing poorly on both training and test data.

Variance refers to the sensitivity of the model to fluctuations in the training data. A model with high variance fits the training data very closely but fails to generalise, performing well on training data but poorly on test data.

The bias-variance tradeoff describes the tension between these two sources of error. Increasing model complexity typically reduces bias but increases variance. Reducing model complexity typically increases bias but reduces variance. Regularisation techniques attempt to reduce variance without introducing too much additional bias.

## Baseline Comparison

An evaluation metric only becomes meaningful when compared to a baseline. A baseline is the performance of a simple, unsophisticated approach to the same problem. Common baselines include always predicting the most common class, predicting the mean of the target variable, or using a simple rule-based system.

If a complex model barely outperforms a naive baseline, the additional complexity may not be justified. Baseline comparisons are also important for understanding the difficulty of a task — a retrieval system that achieves 60 percent precision at 1 may be excellent on a hard task but poor on an easy one.
