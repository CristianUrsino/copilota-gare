"""aikit — la libreria del corso usata dal progetto.

Moduli:
  - loaders/: load(path) -> list[Document], un loader per formato (PDF, DOCX, HTML, Markdown, testo).
  - clean.py: pulizia del testo a step componibili; pipeline_for(path) sceglie gli step per estensione.
  - chunk.py: strategie di chunking (fissa, ricorsiva, semantica).
  - embeddings.py: embed() con backend OpenAI o locale; cosine_similarity().
  - vectorstore.py: collection ChromaDB persistente, upsert e ricerca per similarità.
  - llm_client.py: LLMClient e cost_usd() per il costo di una chiamata.
"""
