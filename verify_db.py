"""Verify the ChromaDB database contents."""

import chromadb
import config


def main():
    db = chromadb.PersistentClient(path=str(config.DB_PATH))
    collection = db.get_collection(name=config.COLLECTION_NAME)
    results = collection.get(include=["documents"])

    total = len(results["ids"])
    docs = results["documents"]

    print(f"\n{'='*60}")
    print("DATABASE VERIFICATION")
    print(f"{'='*60}")
    print(f"\nPath: {config.DB_PATH}")
    print(f"Collection: {config.COLLECTION_NAME}")
    print(f"Total chunks: {total}")

    print(f"\n{'-'*60}")
    print("SAMPLE CHUNKS")
    print(f"{'-'*60}")

    print(f"\n1. First chunk:\n   {docs[0][:100]}...")
    print(f"\n2. Middle chunk (#{total//2}):\n   {docs[total//2][:100]}...")
    print(f"\n3. Last chunk:\n   {docs[-1][:100]}...")

    print(f"\n{'-'*60}")
    print("CHARACTER MENTIONS")
    print(f"{'-'*60}\n")

    for name in ["Frodo", "Gandalf", "Aragorn", "Sam", "Legolas", "Gimli"]:
        count = sum(1 for doc in docs if name in doc)
        print(f"   {name}: {count} chunks")

    print(f"\n{'='*60}")
    print(f"[OK] Database verified successfully")
    print(f"{'='*60}\n")


if __name__ == "__main__":
    main()
