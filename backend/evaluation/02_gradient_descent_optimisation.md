# Gradient Descent and Optimisation

## The Goal of Optimisation

Training a machine learning model is fundamentally an optimisation problem. The model has a set of parameters — weights and biases — and a loss function that measures how wrong its predictions are. The goal is to find the values of the parameters that minimise the loss function.

The loss function forms a surface in a high-dimensional space. Each point on the surface corresponds to a different setting of the parameters, and the height of the surface at that point is the value of the loss. The training process is a search for the lowest point on this surface.

## What is Gradient Descent?

Gradient descent is the most widely used algorithm for minimising the loss function in neural networks. The core idea is simple: compute the slope of the loss function with respect to each parameter, and take a small step in the direction that goes downhill.

The gradient is a vector that points in the direction of steepest increase in the loss function. By moving in the opposite direction of the gradient, the algorithm moves towards lower values of the loss. This update happens repeatedly until the loss stops decreasing or a maximum number of steps is reached.

The size of each step is controlled by a hyperparameter called the learning rate. A large learning rate causes the algorithm to take big steps, which can overshoot the minimum and cause training to diverge. A small learning rate causes the algorithm to take tiny steps, which makes training slow and can cause it to get stuck in local minima.

## Stochastic and Mini-Batch Gradient Descent

In standard gradient descent, the gradient is computed over the entire training dataset before each parameter update. This is called batch gradient descent. For large datasets this is impractical because computing the gradient over millions of examples takes too long.

Stochastic gradient descent computes the gradient using only a single randomly chosen training example at each step. This is much faster but the gradient estimate is noisy, causing the loss to fluctuate rather than decrease smoothly.

Mini-batch gradient descent strikes a balance. The gradient is computed over a small random subset of the training data, called a mini-batch. Typical batch sizes are 32, 64, or 128 examples. Mini-batch gradient descent is the approach used in almost all modern deep learning systems. It benefits from the computational efficiency of matrix operations on GPUs while still providing a reasonably accurate gradient estimate.

## The Learning Rate

Choosing a good learning rate is one of the most important decisions in training a neural network. If the learning rate is too large, the updates overshoot the minimum and the loss may oscillate or even increase. If the learning rate is too small, training is very slow and may get stuck.

Learning rate schedules gradually reduce the learning rate during training. A common approach is to start with a relatively large learning rate and then reduce it by a fixed factor every few epochs. Another approach is cosine annealing, which smoothly reduces the learning rate following a cosine curve.

Warm-up is a technique where the learning rate starts very small, increases linearly over the first few hundred steps, and then follows a schedule from that point. Warm-up helps stabilise training in the early stages when the parameters are far from their optimal values.

## Adaptive Optimisers

Standard gradient descent uses the same learning rate for all parameters. Adaptive optimisers automatically adjust the learning rate for each parameter individually based on the history of its gradients.

Adam, which stands for Adaptive Moment Estimation, is the most widely used optimiser in deep learning. It maintains a running estimate of both the first moment of the gradient (the mean) and the second moment (the uncentred variance). It divides the learning rate by the square root of the second moment, which effectively gives parameters that receive large gradients a smaller effective learning rate and parameters that receive small gradients a larger effective learning rate.

AdaGrad accumulates the squared gradients over all previous steps and divides the learning rate by the square root of this accumulated sum. This causes the learning rate to decrease more aggressively for parameters that frequently receive large gradients.

RMSProp is similar to AdaGrad but uses an exponentially decaying average of squared gradients rather than a cumulative sum, preventing the learning rate from decreasing too rapidly.

## Local Minima and Saddle Points

The loss surface of a deep neural network has many local minima — points where the loss is lower than all nearby points, but not the global lowest point. Early researchers worried that gradient descent would get trapped in poor local minima.

Research has shown that in high-dimensional spaces, most local minima have similar loss values to the global minimum. The more serious problem is saddle points, where the loss is at a minimum along some dimensions but at a maximum along others. Stochastic gradient descent naturally escapes saddle points due to the noise in its gradient estimates.

## Momentum

Momentum is a technique that accelerates gradient descent by accumulating a velocity vector in directions of persistent reduction in the loss. Instead of updating parameters using only the current gradient, momentum includes a fraction of the previous update. This helps the optimiser build up speed in consistent directions and dampens oscillations in directions where the gradient changes sign frequently.
