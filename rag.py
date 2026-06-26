#!/usr/bin/env python3
"""RAG command-line tool.

Usage:
    python rag.py ingest [path]     Index a file/folder (default: ./docs)
    python rag.py ask "question"    Ask a single question
    python rag.py chat              Interactive question/answer loop
    python rag.py status            Show how many chunks are indexed
    python rag.py reset             Delete the whole index
"""
import argparse

from dotenv import load_dotenv

load_dotenv()  # load ANTHROPIC_API_KEY (and any RAG_* overrides) from .env

import config  # noqa: E402  (import after load_dotenv so env vars apply)


def cmd_ingest(args):
    from ingest import ingest
    ingest(args.path or config.DOCS_DIR)


def cmd_ask(args):
    from query import answer
    sources = answer(args.question)
    if sources:
        print("\nSources: " + ", ".join(sources))


def cmd_chat(args):
    from query import answer
    print("RAG chat — ask about your documents. Type 'exit' or Ctrl-C to quit.\n")
    try:
        while True:
            question = input("you > ").strip()
            if question.lower() in {"exit", "quit"}:
                break
            if not question:
                continue
            print("\nbot > ", end="", flush=True)
            sources = answer(question)
            if sources:
                print("      (sources: " + ", ".join(sources) + ")")
            print()
    except (KeyboardInterrupt, EOFError):
        print("\nbye")


def cmd_status(args):
    from store import get_collection
    print(f"{get_collection().count()} chunks indexed in {config.DB_DIR}")


def cmd_reset(args):
    import chromadb
    client = chromadb.PersistentClient(path=str(config.DB_DIR))
    try:
        client.delete_collection(config.COLLECTION_NAME)
        print("Index cleared.")
    except Exception:
        print("Nothing to clear.")


def main():
    parser = argparse.ArgumentParser(description="Local RAG over your documents.")
    sub = parser.add_subparsers(dest="command", required=True)

    p = sub.add_parser("ingest", help="index a file or folder (default ./docs)")
    p.add_argument("path", nargs="?", help="file or folder to ingest")
    p.set_defaults(func=cmd_ingest)

    p = sub.add_parser("ask", help="ask a single question")
    p.add_argument("question", help="the question, in quotes")
    p.set_defaults(func=cmd_ask)

    sub.add_parser("chat", help="interactive Q&A loop").set_defaults(func=cmd_chat)
    sub.add_parser("status", help="show index size").set_defaults(func=cmd_status)
    sub.add_parser("reset", help="delete the index").set_defaults(func=cmd_reset)

    args = parser.parse_args()
    args.func(args)


if __name__ == "__main__":
    main()
