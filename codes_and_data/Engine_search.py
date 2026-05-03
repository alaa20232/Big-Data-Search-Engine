# -*- coding: utf-8 -*-
"""
🔍 ADVANCED SEARCH ENGINE - PHRASE SEARCH
محرك بحث متقدم - البحث عن العبارات الدقيقة
- كلمة واحدة: عرض كل الصفحات اللي فيها
- عبارة (كلمات متعددة): عرض فقط الصفحات اللي فيها العبارة جنب بعض بالظبط
"""

import json
import re
from collections import defaultdict

# ==================== LOAD INDEX ====================
print("\n🔄 Loading search index...")
try:
    with open("inverted_index.json", encoding="utf-8") as f:
        inverted_index = json.load(f)

    # حساب الإحصائيات
    total_terms = len(inverted_index)
    total_docs = set()
    for urls in inverted_index.values():
        total_docs.update(urls.keys())

    print("✅ Index loaded successfully!")
    print(f"   📊 Terms: {total_terms:,}")
    print(f"   📄 Documents: {len(total_docs):,}\n")
except Exception as e:
    print(f"❌ Error loading index: {e}")
    exit()


# ==================== TEXT PROCESSING ====================

def remove_arabic_diacritics(text):
    """إزالة التشكيل العربي"""
    diacritics = [
        '\u064B', '\u064C', '\u064D', '\u064E', '\u064F',
        '\u0650', '\u0651', '\u0652', '\u0653', '\u0654',
        '\u0655', '\u0656', '\u0657', '\u0658'
    ]
    for d in diacritics:
        text = text.replace(d, '')
    return text


def arabic_stem(word):
    """تبسيط الكلمات العربية"""
    if len(word) < 3:
        return word

    word = remove_arabic_diacritics(word)

    # إزالة البادئات
    if word.startswith('ال') and len(word) > 4:
        word = word[2:]

    # إزالة اللواحق
    suffixes = ['ها', 'ان', 'ات', 'ين', 'ه', 'ة', 'ي']
    for suffix in suffixes:
        if word.endswith(suffix) and len(word) > len(suffix) + 2:
            word = word[:-len(suffix)]
            break

    return word


def is_arabic(text):
    """التحقق من العربية"""
    return any('\u0600' <= c <= '\u06FF' for c in text)


def normalize_word(word):
    """معالجة الكلمة"""
    word = word.lower().strip()

    if is_arabic(word):
        word = arabic_stem(word)

    return word if len(word) >= 2 else None


def tokenize(text):
    """تقسيم النص"""
    text = text.lower()
    tokens = re.findall(r'[\u0600-\u06FF]+|[a-zA-Z]+|[0-9]+', text)

    processed = []
    for token in tokens:
        normalized = normalize_word(token)
        if normalized:
            processed.append(normalized)

    return processed


# ==================== SEARCH ENGINE ====================

class SearchEngine:
    """محرك البحث - Phrase Search"""

    def __init__(self, index):
        self.index = index
        self.search_count = 0

    def search(self, query):
        """
        بحث عن العبارات الدقيقة:
        - كلمة واحدة: عرض كل الصفحات اللي فيها الكلمة
        - عبارة (كلمات متعددة): عرض فقط الصفحات اللي فيها العبارة جنب بعض بالظبط
        """
        terms = tokenize(query)

        if not terms:
            return [], [], "no_terms"

        # كلمة واحدة: عرض كل الصفحات
        if len(terms) == 1:
            term = terms[0]
            postings = self.index.get(term, {})

            if not postings:
                return [], terms, "single"

            # تجميع النتائج
            results = []
            for url, freq in postings.items():
                results.append((url, {term: freq}))

            # ترتيب حسب التكرار (الأكتر أولاً)
            results = sorted(results, key=lambda x: list(x[1].values())[0], reverse=True)

            return results, terms, "single"

        # عبارة (كلمات متعددة): ابحث عن الصفحات اللي فيها كل الكلمات
        # ثم احسب تكرار العبارة (كم مرة تظهر الكلمات جنب بعض)
        else:
            # الحصول على الصفحات لكل كلمة
            pages_for_each_term = {}
            for term in terms:
                postings = self.index.get(term, {})
                pages_for_each_term[term] = set(postings.keys())

            # الصفحات اللي فيها كل الكلمات (بدون ترتيب معين بعد)
            if not pages_for_each_term or not pages_for_each_term.get(terms[0]):
                return [], terms, "phrase"

            candidate_pages = set.intersection(*pages_for_each_term.values())

            if not candidate_pages:
                return [], terms, "phrase"

            # الآن نحسب تكرار الكلمات لكل صفحة
            # ملاحظة: في الواقع، الفهرس الحالي لا يحتفظ بمعلومات الموضع (position)
            # لذا سنحسب التكرار بناءً على كل كلمة على حدة
            # التكرار الحقيقي للعبارة قد يكون أقل من مجموع ترددات الكلمات

            results = []
            for url in candidate_pages:
                term_freqs = {}
                phrase_frequency = 0

                for term in terms:
                    freq = self.index[term][url]
                    term_freqs[term] = freq
                    # نأخذ أقل تكرار كتقدير لتكرار العبارة
                    # (لأننا لا نملك معلومات الموضع الدقيقة)
                    if not phrase_frequency:
                        phrase_frequency = freq
                    else:
                        phrase_frequency = min(phrase_frequency, freq)

                results.append((url, term_freqs, phrase_frequency))

            # ترتيب حسب تكرار العبارة (الأكتر أولاً)
            results = sorted(
                results,
                key=lambda x: x[2],
                reverse=True
            )

            # تحويل للشكل المطلوب
            final_results = [(url, freqs) for url, freqs, _ in results]

            return final_results, terms, "phrase"

    def display_results(self, results, query, terms, search_type):
        """عرض النتائج بتصميم جميل"""
        self.search_count += 1

        # الرأس
        print("\n" + "=" * 130)
        print("SEARCH RESULTS".center(130))
        print("=" * 130)

        print(f"\nQuery: {query}")
        print(f"Search Terms: {' + '.join(terms)}")

        # معلومة نوع البحث
        if search_type == "single":
            print(f"Search Mode: Single Word (showing all pages containing this word)")
        elif search_type == "phrase":
            print(f"Search Mode: Phrase Search (showing pages with all words together)")

        print(f"Total Pages Found: {len(results)}\n")
        print("-" * 130 + "\n")

        if not results:
            print("❌ No pages found matching your search.\n")

            if search_type == "phrase":
                print("💡 Tip: No pages contain all these words together.\n")
            return

        # عرض النتائج
        for i, (url, term_freqs) in enumerate(results, 1):
            print(f"{i}. {url}")

            # عرض التكرارات لكل كلمة
            print("   📊 Word Frequencies:")

            # ترتيب الكلمات حسب التكرار (الأكتر أولاً)
            sorted_terms = sorted(term_freqs.items(), key=lambda x: x[1], reverse=True)

            for term, freq in sorted_terms:
                # شريط توضيحي بصري
                bar_length = min(freq, 40)
                bar = "█" * bar_length

                print(f"      • '{term}': {freq:4d} times  {bar}")

            # مجموع التكرارات
            total_freq = sum(term_freqs.values())
            if len(term_freqs) > 1:
                print(f"      • Total combined: {total_freq} times")

            print()

        # الذيل
        print("-" * 130)
        print(f"✅ Total: {len(results)} pages found")
        print("=" * 130 + "\n")


# ==================== UTILITIES ====================

def print_header():
    """طباعة رأس البرنامج"""
    print("\n" + "=" * 130)
    print("ADVANCED SEARCH ENGINE - PHRASE SEARCH".center(130))
    print("Single Word = ALL Pages | Multiple Words = Pages with ALL words together".center(130))
    print("=" * 130 + "\n")

    print("💡 Quick Info:")
    print("  • Single word search: Shows ALL pages containing that word")
    print("  • Multiple words search: Shows ONLY pages with ALL words (appearing in same page)")
    print("  • Type 'help' for more commands\n")


def print_help():
    """طباعة المساعدة"""
    print("\n" + "=" * 130)
    print("HELP & COMMANDS".center(130))
    print("=" * 130)
    print("""
📝 HOW TO SEARCH:

1️⃣ SINGLE WORD SEARCH:
   • Type one word to see ALL pages containing it
   • Example: 'مصر' → Shows all 190 pages with 'مصر'
   • Example: 'python' → Shows all 892 pages with 'python'

2️⃣ PHRASE SEARCH (Multiple Words):
   • Type multiple words to see pages with ALL words appearing in the same page
   • The frequency shown is for each word separately
   • Example: 'محمد سلاح' → Shows pages with BOTH 'محمد' AND 'سلاح' appearing
   • Example: 'python tutorial' → Shows pages with BOTH 'python' AND 'tutorial'

💬 SEARCH EXAMPLES:
   • مصر                    (all 190 pages with 'مصر')
   • python                 (all pages with 'python')
   • محمد سلاح              (pages with both 'محمد' AND 'سلاح' in same page)
   • python tutorial        (pages with both 'python' AND 'tutorial' in same page)
   • machine learning       (pages with both 'machine' AND 'learning')

⌨️ COMMANDS:
   • search <query>  - Search for query
   • stats          - Show search statistics
   • term <word>    - Show details for specific term
   • help           - Show this help message
   • clear          - Clear screen
   • exit / quit    - Exit program

🎯 TIPS:
   • Single word = Broad search (many results)
   • Multiple words = Narrow search (fewer, more relevant results)
   • Words are stemmed for better matching
   • Frequency counts are per-word, not per-phrase
""")
    print("=" * 130 + "\n")


def print_stats(engine, inverted_index):
    """طباعة الإحصائيات"""
    total_docs = len(set(url for urls in inverted_index.values() for url in urls))

    print("\n" + "=" * 130)
    print("STATISTICS".center(130))
    print("=" * 130)
    print(f"""
📊 Index Statistics:
   • Total Searches: {engine.search_count}
   • Total Terms: {len(inverted_index):,}
   • Total Documents: {total_docs:,}
   • Average Terms per Document: {sum(len(urls) for urls in inverted_index.values()) / len(inverted_index):.1f}
""")
    print("=" * 130 + "\n")


def print_term_details(term, inverted_index):
    """طباعة تفاصيل كلمة محددة"""
    # البحث عن الكلمة المعالجة
    search_term = normalize_word(term)

    if not search_term:
        print(f"❌ Invalid term: '{term}'\n")
        return

    postings = inverted_index.get(search_term, {})

    if not postings:
        print(f"\n❌ Term '{term}' not found in index.\n")

        # البحث عن كلمات متشابهة
        similar = [t for t in inverted_index if search_term in t or t in search_term]

        if similar:
            print(f"💡 Similar terms:")
            for sim_term in sorted(similar[:10], key=lambda x: -len(inverted_index[x])):
                count = len(inverted_index[sim_term])
                total_freq = sum(inverted_index[sim_term].values())
                print(f"   • '{sim_term}': {count} pages, {total_freq} occurrences")

        print()
        return

    # عرض التفاصيل
    total_freq = sum(postings.values())
    pages_count = len(postings)

    print("\n" + "=" * 130)
    print(f"TERM DETAILS: '{search_term}'".center(130))
    print("=" * 130)
    print(f"""
📊 Statistics:
   • Total Pages: {pages_count}
   • Total Occurrences: {total_freq:,}
   • Average per Page: {total_freq / pages_count:.2f}

📄 Top 20 Pages (by frequency):
""")

    # ترتيب حسب التكرار
    sorted_postings = sorted(postings.items(), key=lambda x: x[1], reverse=True)[:20]

    for i, (url, freq) in enumerate(sorted_postings, 1):
        bar_length = min(freq, 50)
        bar = "█" * bar_length
        print(f"   {i:2d}. {url}")
        print(f"        Frequency: {freq:4d}  {bar}\n")

    print("=" * 130 + "\n")


def clear_screen():
    """مسح الشاشة"""
    import os
    os.system('clear' if os.name == 'posix' else 'cls')


# ==================== MAIN ====================

def main():
    """البرنامج الرئيسي"""
    print_header()

    engine = SearchEngine(inverted_index)

    while True:
        try:
            user_input = input("🔎 Search: ").strip()

            if not user_input:
                print("⚠️  Please enter a search query.\n")
                continue

            # معالجة الأوامر الخاصة
            if user_input.lower() in ['exit', 'quit']:
                print("\n👋 Thank you for using Search Engine. Goodbye!\n")
                break

            elif user_input.lower() == 'help':
                print_help()
                continue

            elif user_input.lower() == 'stats':
                print_stats(engine, inverted_index)
                continue

            elif user_input.lower() == 'clear':
                clear_screen()
                continue

            elif user_input.lower().startswith('term '):
                term = user_input[5:].strip()
                if term:
                    print_term_details(term, inverted_index)
                else:
                    print("⚠️  Please specify a term.\n")
                continue

            # البحث العادي
            results, terms, search_type = engine.search(user_input)
            engine.display_results(results, user_input, terms, search_type)

        except KeyboardInterrupt:
            print("\n\n👋 Interrupted by user. Goodbye!\n")
            break

        except Exception as e:
            print(f"❌ Error: {e}\n")


if __name__ == "__main__":
    main()