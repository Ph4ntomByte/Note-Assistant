# Transformers and the Attention Mechanism

## The Problem with Recurrent Networks

Before transformers, sequential data such as text was processed using recurrent neural networks. A recurrent network processes one token at a time, maintaining a hidden state that carries information from previous steps. This sequential nature has two major problems.

First, recurrent networks are slow to train because each step depends on the output of the previous step, making parallelisation impossible. Second, they struggle to capture long-range dependencies. Information from the beginning of a long sequence must travel through many steps to influence the processing of tokens near the end, and it often gets diluted or lost along the way.

The Transformer architecture, introduced in the paper "Attention is All You Need" in 2017, solved both problems by processing all tokens in parallel and using a mechanism called self-attention to allow every position in the sequence to directly attend to every other position.

## What is Attention?

Attention is a mechanism that allows a model to focus on the most relevant parts of the input when producing each element of the output. It was originally developed as an addition to recurrent networks for machine translation, where the model needed to align words in the source language with words in the target language.

The key insight is that different words in a sentence contribute different amounts of information to understanding any given word. When processing the word "bank" in a sentence, whether it refers to a financial institution or a riverbank depends heavily on surrounding words like "money" or "river". Attention allows the model to weigh the importance of every other word when building a representation of the word in question.

## Self-Attention

Self-attention, also called intra-attention, is the version used in transformers. Instead of attending to an encoder output, each token in the sequence attends to all other tokens in the same sequence.

For each token, three vectors are computed from its embedding: a query vector, a key vector, and a value vector. These are produced by multiplying the token embedding by three learned weight matrices.

To compute the attention score between one token and another, the query vector of the first token is compared against the key vector of the second token using a dot product. A high dot product means the two tokens are highly relevant to each other. These scores are then scaled and passed through a softmax function to produce a probability distribution over all positions.

The output for each token is computed as a weighted sum of the value vectors of all tokens, where the weights are the attention probabilities. This allows each token to gather information from all other tokens, with the amount of information gathered proportional to the attention score.

## Multi-Head Attention

A single attention mechanism can only capture one type of relationship between tokens at a time. Multi-head attention runs several attention operations in parallel, each with its own set of query, key, and value weight matrices. Each "head" can learn to attend to different types of relationships — for example, one head might track syntactic dependencies while another tracks semantic similarity.

The outputs of all attention heads are concatenated and projected back to the original embedding dimension using another learned weight matrix. This allows the model to simultaneously capture multiple different types of relationships between tokens.

## The Transformer Architecture

A transformer consists of a stack of identical layers. Each layer contains two main components: a multi-head self-attention mechanism and a feed-forward network.

The self-attention mechanism allows tokens to exchange information with each other. The feed-forward network applies the same transformation independently to each token position. Both components are followed by layer normalisation and include a residual connection that adds the input of the component to its output, which helps gradients flow through deep networks.

Positional encoding is added to the token embeddings before the first layer to give the model information about the position of each token in the sequence. Without positional encoding, the model would treat the input as an unordered set because the self-attention operation itself is permutation-invariant.

## BERT and Language Model Pre-training

BERT, which stands for Bidirectional Encoder Representations from Transformers, showed that transformer encoders pre-trained on large amounts of unlabelled text could be fine-tuned on downstream tasks with relatively small amounts of task-specific labelled data.

BERT is pre-trained using two objectives. The first is masked language modelling, where random tokens in the input are replaced with a special mask token and the model is trained to predict the original tokens. The second is next sentence prediction, where the model is trained to predict whether two sentences appeared consecutively in the original text.

The bidirectional nature of BERT is important. Unlike earlier language models that only used context from the left of each token, BERT uses context from both the left and the right simultaneously.

## Sentence Transformers

Standard BERT models produce different embeddings for each token. To get a single embedding for an entire sentence or passage, some form of pooling is needed. Mean pooling, which averages the token embeddings, is commonly used.

Sentence Transformers fine-tune BERT-style models specifically for the task of producing sentence embeddings that are useful for semantic similarity. They are trained using pairs of sentences with known similarity scores, pushing similar sentences close together in embedding space and dissimilar sentences far apart. The all-MiniLM-L6-v2 model is a small, fast, and effective sentence transformer widely used for semantic search applications.
