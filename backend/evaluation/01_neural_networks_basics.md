# Neural Networks: Building Blocks of Deep Learning

## What is a Neural Network?

A neural network is a computational system loosely inspired by the structure of the human brain. It consists of layers of interconnected nodes called neurons. Each neuron takes a set of numerical inputs, multiplies each input by a weight, sums everything together, adds a bias value, and passes the result through an activation function to produce an output.

The simplest neural network has three types of layers. The input layer receives the raw data — for example, the pixel values of an image or the word embeddings of a sentence. The hidden layers transform the input through a series of learnable operations. The output layer produces the final prediction, such as a class label or a continuous value.

## Weights and Biases

Weights are the learnable parameters that determine how strongly one neuron influences another. A high positive weight means the input strongly activates the receiving neuron. A high negative weight suppresses it. A weight close to zero means the connection has little influence.

Biases are additional learnable parameters added to each neuron. They allow the network to shift its activation function left or right, giving the model more flexibility to fit the training data. Without biases, every decision boundary in the network would be forced to pass through the origin.

During training, both weights and biases are adjusted incrementally using an algorithm called backpropagation combined with gradient descent.

## Activation Functions

Without activation functions, a neural network would simply be a chain of linear transformations. No matter how many layers were stacked, the entire network would collapse into a single linear function. Activation functions introduce non-linearity, allowing the network to learn complex patterns.

The most commonly used activation function in modern deep learning is the Rectified Linear Unit, known as ReLU. ReLU outputs the input directly if it is positive, and outputs zero if the input is negative. This simple rule is computationally efficient and works well in practice.

The sigmoid function squashes any input into a range between zero and one. It was widely used in early neural networks, especially for binary classification output layers, because its output can be interpreted as a probability.

The softmax function is used in the output layer for multi-class classification. It takes a vector of raw scores and converts them into a probability distribution that sums to one, with higher scores corresponding to higher probabilities.

## How Neural Networks Learn

Neural networks learn by minimising a loss function. The loss function measures how far the network's predictions are from the true labels. Common loss functions include mean squared error for regression problems and cross-entropy loss for classification problems.

Learning happens in repeated cycles called epochs. In each epoch, the training data is passed through the network in small batches. For each batch, the network makes predictions, the loss is computed, and then the gradients of the loss with respect to every weight and bias are calculated using backpropagation. The weights are then updated by a small amount in the direction that reduces the loss.

## Overfitting and Generalisation

A neural network that memorises the training data but fails on new examples is said to overfit. Overfitting happens when the model has too many parameters relative to the amount of training data, or when training runs for too many epochs.

Common techniques to reduce overfitting include dropout, which randomly sets a fraction of neuron outputs to zero during training, and weight regularisation, which adds a penalty to the loss function proportional to the size of the weights. Data augmentation, which artificially increases the size and diversity of the training set, is another effective strategy.

Generalisation refers to how well a model performs on data it has not seen during training. The goal of machine learning is to build models that generalise well, not just models that fit the training data.

## Deep vs Shallow Networks

A shallow network has one or two hidden layers. A deep network has many hidden layers — modern networks used for image recognition or language processing can have hundreds of layers. Deeper networks can learn more abstract and hierarchical representations of the data.

The first layers of a deep network typically learn simple low-level features such as edges in an image. Middle layers combine those features into more complex patterns such as shapes. The final layers combine shapes into high-level concepts such as objects or categories.

Training very deep networks is challenging because gradients can become very small as they propagate backwards through many layers, a problem called the vanishing gradient problem. Techniques such as residual connections, batch normalisation, and careful weight initialisation help address this issue.
