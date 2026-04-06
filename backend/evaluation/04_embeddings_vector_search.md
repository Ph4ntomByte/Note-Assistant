# Embeddings and Vector Search

## What is an Embedding?

An embedding is a dense numerical vector that represents a piece of data — a word, a sentence, an image, or any other object — in a continuous vector space. Unlike one-hot encodings where each item is represented as a sparse vector with a single one and all other values zero, embeddings pack meaningful information into every dimension.

The defining property of a good embedding is that items with similar meanings or properties are mapped to vectors that are close together in the embedding space. This geometric property allows embeddings to capture relationships that cannot be expressed by simple feature engineering.

Word embeddings like Word2Vec demonstrated that words with similar meanings end up close together after training. The classic example is that the vector for "king" minus the vector for "man" plus the vector for "woman" gives a vector close to "queen". This shows that the embedding space has captured semantic relationships between words.

## How Sentence Embeddings are Produced

Sentence embeddings extend the idea of word embeddings to entire sentences or passages. A sentence embedding model processes all the words in the input simultaneously using a transformer encoder and then aggregates the resulting token representations into a single fixed-length vector.

The aggregation step is typically mean pooling, where the transformer output vectors for all tokens are averaged together. The result is a single vector of fixed dimensionality that represents the entire sentence. The dimensionality of the output vector depends on the model — common sizes are 384, 768, and 1536 dimensions.

The key advantage of sentence embeddings over word embeddings is that they capture the meaning of the entire sentence in context, not just individual words. The sentence "I did not enjoy the film" and "The movie was terrible" will produce similar sentence embeddings even though they share no words.

## Cosine Similarity and Distance

The most common way to measure the similarity between two embedding vectors is cosine similarity. Cosine similarity computes the cosine of the angle between two vectors. Two vectors pointing in exactly the same direction have a cosine similarity of one. Two orthogonal vectors have a cosine similarity of zero. Two vectors pointing in opposite directions have a cosine similarity of negative one.

Cosine similarity is preferred over Euclidean distance for comparing text embeddings because it is invariant to the magnitude of the vectors. Two sentences with the same meaning but different lengths will produce embeddings with different magnitudes due to the mean pooling operation, but their directions in the embedding space will be similar. Cosine similarity captures this directional similarity regardless of magnitude.

Cosine distance is simply one minus cosine similarity. It ranges from zero for identical directions to two for opposite directions. Vector databases typically sort results by cosine distance ascending to retrieve the most similar items first.

## Vector Databases and Similarity Search

A vector database stores embedding vectors alongside their associated data and provides efficient search operations. Given a query vector, the database returns the stored vectors that are most similar to the query, typically measured by cosine or Euclidean distance.

Naive similarity search requires comparing the query vector against every stored vector, which becomes slow as the number of vectors grows. For personal-scale applications with thousands of vectors, this exact search is fast enough. For large-scale applications with millions or billions of vectors, approximate nearest-neighbour algorithms are used.

The pgvector extension for PostgreSQL adds a native vector column type and similarity search operators directly to a relational database. This allows vector search to be integrated with conventional SQL queries, enabling combined filtering by structured metadata and vector similarity in a single query.

## Chunking Documents for Retrieval

When indexing documents for retrieval, it is rarely practical to embed the entire document as a single vector. Long documents exceed the token limit of embedding models, and a document-level embedding averages over many topics, making it less useful for precise retrieval.

The standard approach is to split documents into smaller chunks before embedding. Each chunk is embedded independently, and all chunk embeddings are stored in the vector database alongside a reference to the source document.

Chunk size is a critical hyperparameter. Small chunks produce focused embeddings that score well against specific queries, but a single chunk may not contain enough context to answer a question. Large chunks preserve more context but the embedding becomes more diffuse and may not score well against a focused query.

Overlapping chunks address the boundary problem. If consecutive chunks overlap by repeating some text, then important sentences near the boundary will appear in at least one chunk with full context on both sides.

## Retrieval-Augmented Generation

Vector search is the retrieval component of Retrieval-Augmented Generation systems. In a RAG system, a user query is first embedded using the same model used to embed the documents. The most similar document chunks are retrieved from the vector database. These chunks are then provided to a language model as context, along with the original query.

The language model generates its answer by reading the retrieved context rather than relying solely on its pre-trained knowledge. This approach allows the system to answer questions about specific private documents that the language model has never seen, while reducing the risk of hallucination by grounding the answer in retrieved text.

The quality of a RAG system depends heavily on the quality of the retrieval step. If the retrieval misses the relevant chunks, the language model has no basis for a correct answer. Evaluating retrieval quality separately from generation quality is therefore important for diagnosing and improving RAG systems.

## Evaluation of Retrieval Quality

Retrieval quality is typically measured using precision at k, often written as P@k. Given a query with a known relevant document, P@k measures whether the relevant document appears within the top k retrieved results.

Precision at 1 is the strictest metric — it is one if the most relevant result is the correct one, and zero otherwise. Precision at 5 is more lenient — it is one if the correct result appears anywhere in the top 5 retrieved results.

Mean Average Precision averages the precision scores across all queries in the evaluation set. It gives a single number that summarises retrieval quality across many different queries, accounting for both whether the relevant document was retrieved and how high it was ranked.
