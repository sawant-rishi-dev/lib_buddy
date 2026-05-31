#!/usr/bin/env python3
"""
LibraryOS Book Manager – with AI book generation using OpenRouter API.
Add real‑like books by describing any topic. Data stored in books.json.
"""

import json
import os
import requests
from datetime import datetime

DATA_FILE = "books.json"
CONFIG_FILE = "config.json"  # stores API key

def load_config():
    if os.path.exists(CONFIG_FILE):
        with open(CONFIG_FILE, 'r') as f:
            return json.load(f)
    return {}

def save_config(config):
    with open(CONFIG_FILE, 'w') as f:
        json.dump(config, f, indent=2)

def get_api_key():
    config = load_config()
    if 'openrouter_key' in config:
        return config['openrouter_key']
    print("\n🔑 OpenRouter API key required to generate AI books.")
    print("   Get one free at https://openrouter.ai/keys")
    key = input("Enter your OpenRouter API key: ").strip()
    if key:
        config['openrouter_key'] = key
        save_config(config)
        return key
    return None

def generate_book_ai(topic, api_key):
    """Use OpenRouter to generate a complete book entry."""
    url = "https://openrouter.ai/api/v1/chat/completions"
    headers = {
        "Authorization": f"Bearer {api_key}",
        "Content-Type": "application/json"
    }
    prompt = f"""Create a realistic book entry about the topic: "{topic}".
Return ONLY valid JSON in this exact format (no extra text):
{{
  "title": "Full Book Title",
  "author": "Author Name",
  "category": "One of: Technology, Science, Fiction, Fantasy, Philosophy, History, Art, Biography",
  "isbn": "13 digit ISBN (random but plausible)",
  "description": "A 2-3 sentence compelling description of the book.",
  "cover_prompt": "A short visual description for the cover image"
}}
Make the book sound real, creative, and engaging."""
    
    try:
        response = requests.post(url, headers=headers, json={
            "model": "google/gemini-2.0-flash-exp:free",  # you can change model
            "messages": [{"role": "user", "content": prompt}],
            "temperature": 0.8
        }, timeout=30)
        if response.status_code == 200:
            data = response.json()
            content = data['choices'][0]['message']['content']
            # Extract JSON from response (may have markdown)
            content = content.strip()
            if content.startswith("```json"):
                content = content[7:]
            if content.endswith("```"):
                content = content[:-3]
            book_data = json.loads(content)
            # Ensure required fields
            book_data.setdefault("category", "Fiction")
            book_data.setdefault("isbn", str(hash(book_data['title']))[:13])
            return book_data
        else:
            print(f"❌ API error: {response.status_code} - {response.text}")
            return None
    except Exception as e:
        print(f"❌ Failed to generate book: {e}")
        return None

def load_books():
    if os.path.exists(DATA_FILE) and os.path.getsize(DATA_FILE) > 0:
        try:
            with open(DATA_FILE, 'r', encoding='utf-8') as f:
                data = json.load(f)
                if isinstance(data, list):
                    return data
        except:
            pass
    return get_default_books()

def get_default_books():
    return [
        {"id": 1, "title": "The Art of Artificial Intelligence", "author": "Dr. Marcus Chen", "category": "Technology", "isbn": "9780134685991", "description": "Deep dive into modern AI techniques.", "totalCopies": 5, "availableCopies": 3, "coverUrl": "https://picsum.photos/id/0/300/400", "popularity": 92, "avgRating": 4.5},
        {"id": 2, "title": "Quantum Horizons", "author": "Prof. Elena Vasquez", "category": "Science", "isbn": "9780262134729", "description": "Exploring quantum physics.", "totalCopies": 3, "availableCopies": 2, "coverUrl": "https://picsum.photos/id/1/300/400", "popularity": 78, "avgRating": 4.2},
        {"id": 3, "title": "Midnight in the Library", "author": "Isabelle Moreau", "category": "Fiction", "isbn": "9780140283297", "description": "A magical tale set in a secret library.", "totalCopies": 8, "availableCopies": 5, "coverUrl": "https://picsum.photos/id/20/300/400", "popularity": 88, "avgRating": 4.7}
    ]

def save_books(books):
    with open(DATA_FILE, 'w', encoding='utf-8') as f:
        json.dump(books, f, indent=2, ensure_ascii=False)
    print(f"✅ Saved {len(books)} books to {DATA_FILE}")

def get_next_id(books):
    return max([b['id'] for b in books], default=0) + 1

def add_book_manually(books):
    print("\n--- Add New Book (Manual) ---")
    title = input("Title: ").strip()
    author = input("Author: ").strip()
    category = input("Category (Technology/Science/Fiction/Fantasy/Philosophy/History/Art/Biography): ").strip()
    isbn = input("ISBN (optional): ").strip()
    description = input("Description: ").strip()
    total_copies = int(input("Total copies: ") or "1")
    cover_url = input("Cover image URL (or press Enter for random): ").strip()
    if not cover_url:
        cover_url = f"https://picsum.photos/id/{len(books)+100}/300/400"
    
    new_book = {
        "id": get_next_id(books),
        "title": title,
        "author": author,
        "category": category,
        "isbn": isbn,
        "description": description,
        "totalCopies": total_copies,
        "availableCopies": total_copies,
        "coverUrl": cover_url,
        "popularity": 50,
        "avgRating": 0.0
    }
    books.append(new_book)
    print(f"✅ Book '{title}' added with ID {new_book['id']}")

def add_book_ai(books, api_key):
    print("\n--- Generate Book using AI ---")
    topic = input("Describe the book topic or genre (e.g., 'cyberpunk detective story', 'ancient Roman cookbook'): ").strip()
    if not topic:
        print("❌ Topic cannot be empty.")
        return
    print("🤖 Contacting AI... (may take 5-15 seconds)")
    ai_data = generate_book_ai(topic, api_key)
    if not ai_data:
        print("❌ AI generation failed.")
        return
    
    print("\n✨ AI generated the following book:")
    print(f"Title    : {ai_data['title']}")
    print(f"Author   : {ai_data['author']}")
    print(f"Category : {ai_data['category']}")
    print(f"ISBN     : {ai_data['isbn']}")
    print(f"Description: {ai_data['description'][:150]}...")
    confirm = input("\nAdd this book to library? (y/n): ").lower()
    if confirm == 'y':
        total_copies = int(input("Number of copies to add (default 1): ") or "1")
        cover_url = input("Cover image URL (or press Enter for random): ").strip()
        if not cover_url:
            cover_url = f"https://picsum.photos/id/{len(books)+100}/300/400"
        new_book = {
            "id": get_next_id(books),
            "title": ai_data['title'],
            "author": ai_data['author'],
            "category": ai_data['category'],
            "isbn": ai_data['isbn'],
            "description": ai_data['description'],
            "totalCopies": total_copies,
            "availableCopies": total_copies,
            "coverUrl": cover_url,
            "popularity": 50,
            "avgRating": 0.0
        }
        books.append(new_book)
        print(f"✅ AI-generated book added with ID {new_book['id']}")
    else:
        print("❌ Book not added.")

def edit_book(books):
    list_books(books)
    try:
        book_id = int(input("\nEnter the ID of the book to edit: "))
    except ValueError:
        print("Invalid ID")
        return
    book = next((b for b in books if b['id'] == book_id), None)
    if not book:
        print("Book not found")
        return
    print(f"Editing: {book['title']} (ID {book_id})")
    book['title'] = input(f"Title [{book['title']}]: ").strip() or book['title']
    book['author'] = input(f"Author [{book['author']}]: ").strip() or book['author']
    book['category'] = input(f"Category [{book['category']}]: ").strip() or book['category']
    book['isbn'] = input(f"ISBN [{book['isbn']}]: ").strip() or book['isbn']
    book['description'] = input(f"Description [{book['description'][:50]}...]: ").strip() or book['description']
    new_total = input(f"Total copies [{book['totalCopies']}]: ").strip()
    if new_total:
        new_total = int(new_total)
        diff = new_total - book['totalCopies']
        book['totalCopies'] = new_total
        book['availableCopies'] += diff
        if book['availableCopies'] < 0:
            book['availableCopies'] = 0
    cover = input(f"Cover URL [{book['coverUrl'][:50]}...]: ").strip()
    if cover:
        book['coverUrl'] = cover
    print("✅ Book updated")

def delete_book(books):
    list_books(books)
    try:
        book_id = int(input("\nEnter the ID of the book to DELETE: "))
    except ValueError:
        print("Invalid ID")
        return
    book = next((b for b in books if b['id'] == book_id), None)
    if not book:
        print("Book not found")
        return
    confirm = input(f"Are you sure you want to delete '{book['title']}'? (y/n): ").lower()
    if confirm == 'y':
        books.remove(book)
        print(f"✅ Book '{book['title']}' deleted")

def list_books(books):
    print("\n📚 Current Books:")
    print("-" * 70)
    for b in books:
        print(f"ID: {b['id']:3} | {b['title'][:30]:30} | {b['author'][:20]:20} | {b['category']:12} | Copies: {b['availableCopies']}/{b['totalCopies']}")
    print("-" * 70)

def main():
    books = load_books()
    api_key = get_api_key()
    while True:
        print("\n" + "="*60)
        print("📖 LIBRARYOS BOOK MANAGER (AI Enhanced)")
        print("="*60)
        print("1. List all books")
        print("2. Add book manually")
        print("3. 🌟 Generate book using AI (OpenRouter)")
        print("4. Edit a book")
        print("5. Delete a book")
        print("6. Save and Exit")
        choice = input("Choose an option (1-6): ").strip()
        if choice == '1':
            list_books(books)
        elif choice == '2':
            add_book_manually(books)
        elif choice == '3':
            if not api_key:
                print("❌ No API key. Please set it first.")
                api_key = get_api_key()
                if not api_key:
                    continue
            add_book_ai(books, api_key)
        elif choice == '4':
            edit_book(books)
        elif choice == '5':
            delete_book(books)
        elif choice == '6':
            save_books(books)
            print("Goodbye!")
            break
        else:
            print("Invalid choice. Try again.")

if __name__ == "__main__":
    main()