"""
Full seed command for READexia with real Uzbekistan bookstores,
categories, and comprehensive book data with working cover images.
"""
from django.core.management.base import BaseCommand
from catalog.models import Category, Bookstore, Book, BookListing
from decimal import Decimal
import random


class Command(BaseCommand):
    help = "Seed database with comprehensive data"

    def handle(self, *args, **options):
        self.stdout.write("Clearing existing data...")
        BookListing.objects.all().delete()
        Book.objects.all().delete()
        Category.objects.all().delete()
        Bookstore.objects.all().delete()

        # Create Categories
        self.stdout.write("Creating categories...")
        categories = self.create_categories()

        # Create Bookstores
        self.stdout.write("Creating bookstores...")
        bookstores = self.create_bookstores()

        # Create Books
        self.stdout.write("Creating books...")
        books = self.create_books(categories)

        # Create Listings
        self.stdout.write("Creating book listings...")
        self.create_listings(books, bookstores)

        self.stdout.write(self.style.SUCCESS(
            f"Done! Created {len(categories)} categories, {len(bookstores)} stores, "
            f"{len(books)} books with listings."
        ))

    def create_categories(self):
        categories_data = [
            {"name": "Fiction", "name_uz": "Badiiy adabiyot", "name_ru": "Художественная литература", "icon": "bi-book", "order": 1},
            {"name": "Business & Economics", "name_uz": "Biznes va iqtisodiyot", "name_ru": "Бизнес и экономика", "icon": "bi-briefcase", "order": 2},
            {"name": "Self-Development", "name_uz": "O'z-o'zini rivojlantirish", "name_ru": "Саморазвитие", "icon": "bi-person-up", "order": 3},
            {"name": "Science & Technology", "name_uz": "Fan va texnologiya", "name_ru": "Наука и технологии", "icon": "bi-cpu", "order": 4},
            {"name": "Programming", "name_uz": "Dasturlash", "name_ru": "Программирование", "icon": "bi-code-slash", "order": 5},
            {"name": "Children's Books", "name_uz": "Bolalar kitoblari", "name_ru": "Детские книги", "icon": "bi-balloon", "order": 6},
            {"name": "History", "name_uz": "Tarix", "name_ru": "История", "icon": "bi-hourglass", "order": 7},
            {"name": "Psychology", "name_uz": "Psixologiya", "name_ru": "Психология", "icon": "bi-brain", "order": 8},
            {"name": "Religion & Spirituality", "name_uz": "Din va ma'naviyat", "name_ru": "Религия и духовность", "icon": "bi-moon-stars", "order": 9},
            {"name": "Health & Fitness", "name_uz": "Salomatlik va sport", "name_ru": "Здоровье и спорт", "icon": "bi-heart-pulse", "order": 10},
            {"name": "Art & Design", "name_uz": "San'at va dizayn", "name_ru": "Искусство и дизайн", "icon": "bi-palette", "order": 11},
            {"name": "Languages", "name_uz": "Tillar", "name_ru": "Языки", "icon": "bi-translate", "order": 12},
        ]

        categories = {}
        for data in categories_data:
            cat = Category.objects.create(**data)
            categories[data["name"]] = cat
        return categories

    def create_bookstores(self):
        stores_data = [
            {
                "name": "Asaxiy Books",
                "slug": "asaxiy",
                "base_url": "https://asaxiy.uz",
                "logo_url": "https://asaxiy.uz/favicon.ico",
            },
            {
                "name": "Kitobxon",
                "slug": "kitobxon",
                "base_url": "https://kitobxon.com",
                "logo_url": "https://kitobxon.com/favicon.ico",
            },
            {
                "name": "Bookcity.uz",
                "slug": "bookcity",
                "base_url": "https://bookcity.uz",
                "logo_url": "https://bookcity.uz/favicon.ico",
            },
            {
                "name": "Bilimdon",
                "slug": "bilimdon",
                "base_url": "https://bilimdon.uz",
                "logo_url": "https://bilimdon.uz/favicon.ico",
            },
            {
                "name": "Kitob Olami",
                "slug": "kitob-olami",
                "base_url": "https://kitobolami.uz",
                "logo_url": "https://kitobolami.uz/favicon.ico",
            },
            {
                "name": "Book House",
                "slug": "book-house",
                "base_url": "https://bookhouse.uz",
                "logo_url": "https://bookhouse.uz/favicon.ico",
            },
            {
                "name": "Navoiy Nashriyoti",
                "slug": "navoiy",
                "base_url": "https://navoiy-nashr.uz",
                "logo_url": "https://navoiy-nashr.uz/favicon.ico",
            },
            {
                "name": "Sharq Nashriyoti",
                "slug": "sharq",
                "base_url": "https://sharqnashr.uz",
                "logo_url": "https://sharqnashr.uz/favicon.ico",
            },
            {
                "name": "Yangi Asr Avlodi",
                "slug": "yangi-asr",
                "base_url": "https://yangiasravlodi.uz",
                "logo_url": "https://yangiasravlodi.uz/favicon.ico",
            },
            {
                "name": "O'qituvchi Nashriyoti",
                "slug": "oqituvchi",
                "base_url": "https://oqituvchi.uz",
                "logo_url": "https://oqituvchi.uz/favicon.ico",
            },
        ]

        stores = {}
        for data in stores_data:
            store = Bookstore.objects.create(**data)
            stores[data["slug"]] = store
        return stores

    def get_cover_url(self, isbn):
        """Generate Open Library cover URL from ISBN"""
        return f"https://covers.openlibrary.org/b/isbn/{isbn}-L.jpg"

    def create_books(self, categories):
        # Using Open Library covers API which allows hotlinking
        books_data = [
            # Business & Self-Development
            {
                "title": "Atomic Habits",
                "authors": "James Clear",
                "isbn13": "9780735211292",
                "description": "Tiny Changes, Remarkable Results. An Easy & Proven Way to Build Good Habits & Break Bad Ones.",
                "language": "en",
                "published_year": 2018,
                "category": "Self-Development",
                "publisher": "Avery",
                "pages": 320,
                "rating": 4.8,
            },
            {
                "title": "Rich Dad Poor Dad",
                "authors": "Robert T. Kiyosaki",
                "isbn13": "9781612680194",
                "description": "What the Rich Teach Their Kids About Money That the Poor and Middle Class Do Not!",
                "language": "en",
                "published_year": 1997,
                "category": "Business & Economics",
                "publisher": "Plata Publishing",
                "pages": 336,
                "rating": 4.7,
            },
            {
                "title": "The Psychology of Money",
                "authors": "Morgan Housel",
                "isbn13": "9780857197689",
                "description": "Timeless lessons on wealth, greed, and happiness.",
                "language": "en",
                "published_year": 2020,
                "category": "Business & Economics",
                "publisher": "Harriman House",
                "pages": 256,
                "rating": 4.7,
            },
            {
                "title": "Think and Grow Rich",
                "authors": "Napoleon Hill",
                "isbn13": "9781585424337",
                "description": "The landmark bestseller now revised and updated for the 21st century.",
                "language": "en",
                "published_year": 1937,
                "category": "Business & Economics",
                "publisher": "TarcherPerigee",
                "pages": 320,
                "rating": 4.6,
            },
            {
                "title": "The 7 Habits of Highly Effective People",
                "authors": "Stephen R. Covey",
                "isbn13": "9781982137274",
                "description": "Powerful Lessons in Personal Change.",
                "language": "en",
                "published_year": 1989,
                "category": "Self-Development",
                "publisher": "Simon & Schuster",
                "pages": 432,
                "rating": 4.6,
            },
            {
                "title": "Deep Work",
                "authors": "Cal Newport",
                "isbn13": "9781455586691",
                "description": "Rules for Focused Success in a Distracted World.",
                "language": "en",
                "published_year": 2016,
                "category": "Self-Development",
                "publisher": "Grand Central Publishing",
                "pages": 304,
                "rating": 4.5,
            },
            {
                "title": "The Lean Startup",
                "authors": "Eric Ries",
                "isbn13": "9780307887894",
                "description": "How Today's Entrepreneurs Use Continuous Innovation.",
                "language": "en",
                "published_year": 2011,
                "category": "Business & Economics",
                "publisher": "Currency",
                "pages": 336,
                "rating": 4.5,
            },
            {
                "title": "Zero to One",
                "authors": "Peter Thiel",
                "isbn13": "9780804139298",
                "description": "Notes on Startups, or How to Build the Future.",
                "language": "en",
                "published_year": 2014,
                "category": "Business & Economics",
                "publisher": "Currency",
                "pages": 224,
                "rating": 4.5,
            },
            {
                "title": "Good to Great",
                "authors": "Jim Collins",
                "isbn13": "9780066620992",
                "description": "Why Some Companies Make the Leap and Others Don't.",
                "language": "en",
                "published_year": 2001,
                "category": "Business & Economics",
                "publisher": "HarperBusiness",
                "pages": 320,
                "rating": 4.6,
            },
            {
                "title": "How to Win Friends and Influence People",
                "authors": "Dale Carnegie",
                "isbn13": "9780671027032",
                "description": "The only book you need to lead you to success.",
                "language": "en",
                "published_year": 1936,
                "category": "Self-Development",
                "publisher": "Simon & Schuster",
                "pages": 288,
                "rating": 4.7,
            },
            {
                "title": "The Subtle Art of Not Giving a F*ck",
                "authors": "Mark Manson",
                "isbn13": "9780062457714",
                "description": "A Counterintuitive Approach to Living a Good Life.",
                "language": "en",
                "published_year": 2016,
                "category": "Self-Development",
                "publisher": "Harper",
                "pages": 224,
                "rating": 4.5,
            },
            {
                "title": "Mindset: The New Psychology of Success",
                "authors": "Carol S. Dweck",
                "isbn13": "9780345472328",
                "description": "How we can learn to fulfill our potential.",
                "language": "en",
                "published_year": 2006,
                "category": "Self-Development",
                "publisher": "Ballantine Books",
                "pages": 320,
                "rating": 4.6,
            },
            # Programming
            {
                "title": "Python Crash Course",
                "authors": "Eric Matthes",
                "isbn13": "9781593279288",
                "description": "A Hands-On, Project-Based Introduction to Programming.",
                "language": "en",
                "published_year": 2019,
                "category": "Programming",
                "publisher": "No Starch Press",
                "pages": 544,
                "rating": 4.7,
            },
            {
                "title": "Clean Code",
                "authors": "Robert C. Martin",
                "isbn13": "9780132350884",
                "description": "A Handbook of Agile Software Craftsmanship.",
                "language": "en",
                "published_year": 2008,
                "category": "Programming",
                "publisher": "Prentice Hall",
                "pages": 464,
                "rating": 4.7,
            },
            {
                "title": "JavaScript: The Good Parts",
                "authors": "Douglas Crockford",
                "isbn13": "9780596517748",
                "description": "Unearthing the Excellence in JavaScript.",
                "language": "en",
                "published_year": 2008,
                "category": "Programming",
                "publisher": "O'Reilly Media",
                "pages": 176,
                "rating": 4.5,
            },
            {
                "title": "The Pragmatic Programmer",
                "authors": "David Thomas, Andrew Hunt",
                "isbn13": "9780135957059",
                "description": "Your Journey to Mastery, 20th Anniversary Edition.",
                "language": "en",
                "published_year": 2019,
                "category": "Programming",
                "publisher": "Addison-Wesley",
                "pages": 352,
                "rating": 4.8,
            },
            {
                "title": "Learning Python",
                "authors": "Mark Lutz",
                "isbn13": "9781449355739",
                "description": "Powerful Object-Oriented Programming.",
                "language": "en",
                "published_year": 2013,
                "category": "Programming",
                "publisher": "O'Reilly Media",
                "pages": 1648,
                "rating": 4.4,
            },
            {
                "title": "Head First Design Patterns",
                "authors": "Eric Freeman, Elisabeth Robson",
                "isbn13": "9780596007126",
                "description": "A Brain-Friendly Guide to Design Patterns.",
                "language": "en",
                "published_year": 2004,
                "category": "Programming",
                "publisher": "O'Reilly Media",
                "pages": 694,
                "rating": 4.6,
            },
            {
                "title": "Cracking the Coding Interview",
                "authors": "Gayle Laakmann McDowell",
                "isbn13": "9780984782857",
                "description": "189 Programming Questions and Solutions.",
                "language": "en",
                "published_year": 2015,
                "category": "Programming",
                "publisher": "CareerCup",
                "pages": 687,
                "rating": 4.7,
            },
            {
                "title": "Introduction to Algorithms",
                "authors": "Thomas H. Cormen",
                "isbn13": "9780262033848",
                "description": "The comprehensive introduction to algorithms.",
                "language": "en",
                "published_year": 2009,
                "category": "Programming",
                "publisher": "MIT Press",
                "pages": 1312,
                "rating": 4.5,
            },
            # Fiction
            {
                "title": "1984",
                "authors": "George Orwell",
                "isbn13": "9780451524935",
                "description": "A dystopian social science fiction novel and cautionary tale.",
                "language": "en",
                "published_year": 1949,
                "category": "Fiction",
                "publisher": "Signet Classic",
                "pages": 328,
                "rating": 4.7,
            },
            {
                "title": "The Alchemist",
                "authors": "Paulo Coelho",
                "isbn13": "9780062315007",
                "description": "A magical story about following your dreams.",
                "language": "en",
                "published_year": 1988,
                "category": "Fiction",
                "publisher": "HarperOne",
                "pages": 208,
                "rating": 4.6,
            },
            {
                "title": "To Kill a Mockingbird",
                "authors": "Harper Lee",
                "isbn13": "9780060935467",
                "description": "The unforgettable novel of a childhood in a sleepy Southern town.",
                "language": "en",
                "published_year": 1960,
                "category": "Fiction",
                "publisher": "Harper Perennial",
                "pages": 336,
                "rating": 4.8,
            },
            {
                "title": "The Great Gatsby",
                "authors": "F. Scott Fitzgerald",
                "isbn13": "9780743273565",
                "description": "A portrait of the Jazz Age in all of its decadence and excess.",
                "language": "en",
                "published_year": 1925,
                "category": "Fiction",
                "publisher": "Scribner",
                "pages": 180,
                "rating": 4.5,
            },
            {
                "title": "Pride and Prejudice",
                "authors": "Jane Austen",
                "isbn13": "9780141439518",
                "description": "A romantic novel of manners.",
                "language": "en",
                "published_year": 1813,
                "category": "Fiction",
                "publisher": "Penguin Classics",
                "pages": 480,
                "rating": 4.7,
            },
            {
                "title": "The Catcher in the Rye",
                "authors": "J.D. Salinger",
                "isbn13": "9780316769488",
                "description": "A novel about teenage angst and alienation.",
                "language": "en",
                "published_year": 1951,
                "category": "Fiction",
                "publisher": "Little, Brown",
                "pages": 277,
                "rating": 4.3,
            },
            {
                "title": "One Hundred Years of Solitude",
                "authors": "Gabriel García Márquez",
                "isbn13": "9780060883287",
                "description": "The multi-generational story of the Buendía family.",
                "language": "en",
                "published_year": 1967,
                "category": "Fiction",
                "publisher": "Harper Perennial",
                "pages": 417,
                "rating": 4.6,
            },
            {
                "title": "Brave New World",
                "authors": "Aldous Huxley",
                "isbn13": "9780060850524",
                "description": "A dystopian novel set in a futuristic World State.",
                "language": "en",
                "published_year": 1932,
                "category": "Fiction",
                "publisher": "Harper Perennial",
                "pages": 288,
                "rating": 4.5,
            },
            # Psychology
            {
                "title": "Thinking, Fast and Slow",
                "authors": "Daniel Kahneman",
                "isbn13": "9780374533557",
                "description": "A tour of the mind and explains the two systems that drive the way we think.",
                "language": "en",
                "published_year": 2011,
                "category": "Psychology",
                "publisher": "Farrar, Straus and Giroux",
                "pages": 499,
                "rating": 4.6,
            },
            {
                "title": "The Power of Now",
                "authors": "Eckhart Tolle",
                "isbn13": "9781577314806",
                "description": "A Guide to Spiritual Enlightenment.",
                "language": "en",
                "published_year": 1997,
                "category": "Psychology",
                "publisher": "New World Library",
                "pages": 236,
                "rating": 4.6,
            },
            {
                "title": "Man's Search for Meaning",
                "authors": "Viktor E. Frankl",
                "isbn13": "9780807014295",
                "description": "A psychiatrist's experience in Nazi death camps.",
                "language": "en",
                "published_year": 1946,
                "category": "Psychology",
                "publisher": "Beacon Press",
                "pages": 184,
                "rating": 4.7,
            },
            {
                "title": "Influence: The Psychology of Persuasion",
                "authors": "Robert B. Cialdini",
                "isbn13": "9780062937650",
                "description": "The classic book on persuasion.",
                "language": "en",
                "published_year": 1984,
                "category": "Psychology",
                "publisher": "Harper Business",
                "pages": 336,
                "rating": 4.6,
            },
            {
                "title": "Emotional Intelligence",
                "authors": "Daniel Goleman",
                "isbn13": "9780553383713",
                "description": "Why It Can Matter More Than IQ.",
                "language": "en",
                "published_year": 1995,
                "category": "Psychology",
                "publisher": "Bantam",
                "pages": 352,
                "rating": 4.5,
            },
            # Children's Books
            {
                "title": "Harry Potter and the Sorcerer's Stone",
                "authors": "J.K. Rowling",
                "isbn13": "9780590353427",
                "description": "The first book in the Harry Potter series.",
                "language": "en",
                "published_year": 1997,
                "category": "Children's Books",
                "publisher": "Scholastic",
                "pages": 309,
                "rating": 4.9,
            },
            {
                "title": "The Little Prince",
                "authors": "Antoine de Saint-Exupéry",
                "isbn13": "9780156012195",
                "description": "A poetic tale about a young prince who visits various planets.",
                "language": "en",
                "published_year": 1943,
                "category": "Children's Books",
                "publisher": "Mariner Books",
                "pages": 96,
                "rating": 4.8,
            },
            {
                "title": "Charlotte's Web",
                "authors": "E.B. White",
                "isbn13": "9780064400558",
                "description": "A tale of the friendship between a pig named Wilbur and a spider named Charlotte.",
                "language": "en",
                "published_year": 1952,
                "category": "Children's Books",
                "publisher": "Harper",
                "pages": 192,
                "rating": 4.8,
            },
            {
                "title": "The Chronicles of Narnia",
                "authors": "C.S. Lewis",
                "isbn13": "9780066238500",
                "description": "The complete collection of the Narnia series.",
                "language": "en",
                "published_year": 1956,
                "category": "Children's Books",
                "publisher": "HarperCollins",
                "pages": 768,
                "rating": 4.7,
            },
            {
                "title": "Matilda",
                "authors": "Roald Dahl",
                "isbn13": "9780142410370",
                "description": "The story of an extraordinary girl with special powers.",
                "language": "en",
                "published_year": 1988,
                "category": "Children's Books",
                "publisher": "Puffin Books",
                "pages": 240,
                "rating": 4.8,
            },
            # History
            {
                "title": "Sapiens: A Brief History of Humankind",
                "authors": "Yuval Noah Harari",
                "isbn13": "9780062316097",
                "description": "A groundbreaking narrative of humanity's creation and evolution.",
                "language": "en",
                "published_year": 2011,
                "category": "History",
                "publisher": "Harper",
                "pages": 464,
                "rating": 4.7,
            },
            {
                "title": "Guns, Germs, and Steel",
                "authors": "Jared Diamond",
                "isbn13": "9780393354324",
                "description": "The Fates of Human Societies.",
                "language": "en",
                "published_year": 1997,
                "category": "History",
                "publisher": "W. W. Norton",
                "pages": 528,
                "rating": 4.5,
            },
            {
                "title": "A People's History of the United States",
                "authors": "Howard Zinn",
                "isbn13": "9780060838652",
                "description": "American history from the bottom up.",
                "language": "en",
                "published_year": 1980,
                "category": "History",
                "publisher": "Harper Perennial",
                "pages": 729,
                "rating": 4.6,
            },
            {
                "title": "The Silk Roads",
                "authors": "Peter Frankopan",
                "isbn13": "9781101912379",
                "description": "A New History of the World.",
                "language": "en",
                "published_year": 2015,
                "category": "History",
                "publisher": "Vintage",
                "pages": 636,
                "rating": 4.5,
            },
            # Science & Technology
            {
                "title": "A Brief History of Time",
                "authors": "Stephen Hawking",
                "isbn13": "9780553380163",
                "description": "From the Big Bang to Black Holes.",
                "language": "en",
                "published_year": 1988,
                "category": "Science & Technology",
                "publisher": "Bantam",
                "pages": 212,
                "rating": 4.6,
            },
            {
                "title": "Cosmos",
                "authors": "Carl Sagan",
                "isbn13": "9780345539434",
                "description": "A personal voyage through the universe.",
                "language": "en",
                "published_year": 1980,
                "category": "Science & Technology",
                "publisher": "Ballantine Books",
                "pages": 432,
                "rating": 4.7,
            },
            {
                "title": "The Selfish Gene",
                "authors": "Richard Dawkins",
                "isbn13": "9780198788607",
                "description": "A gene-centered view of evolution.",
                "language": "en",
                "published_year": 1976,
                "category": "Science & Technology",
                "publisher": "Oxford University Press",
                "pages": 544,
                "rating": 4.5,
            },
            {
                "title": "The Origin of Species",
                "authors": "Charles Darwin",
                "isbn13": "9780451529060",
                "description": "Darwin's revolutionary theory of evolution.",
                "language": "en",
                "published_year": 1859,
                "category": "Science & Technology",
                "publisher": "Signet",
                "pages": 576,
                "rating": 4.4,
            },
            # Languages
            {
                "title": "English Grammar in Use",
                "authors": "Raymond Murphy",
                "isbn13": "9781108457651",
                "description": "A Self-Study Reference and Practice Book for Intermediate Learners.",
                "language": "en",
                "published_year": 2019,
                "category": "Languages",
                "publisher": "Cambridge University Press",
                "pages": 380,
                "rating": 4.7,
            },
            {
                "title": "Word Power Made Easy",
                "authors": "Norman Lewis",
                "isbn13": "9781101873854",
                "description": "The Complete Handbook for Building a Superior Vocabulary.",
                "language": "en",
                "published_year": 1949,
                "category": "Languages",
                "publisher": "Anchor",
                "pages": 528,
                "rating": 4.6,
            },
            # Health & Fitness
            {
                "title": "Why We Sleep",
                "authors": "Matthew Walker",
                "isbn13": "9781501144325",
                "description": "Unlocking the Power of Sleep and Dreams.",
                "language": "en",
                "published_year": 2017,
                "category": "Health & Fitness",
                "publisher": "Scribner",
                "pages": 368,
                "rating": 4.7,
            },
            {
                "title": "The 4-Hour Body",
                "authors": "Timothy Ferriss",
                "isbn13": "9780307463630",
                "description": "An Uncommon Guide to Rapid Fat-Loss.",
                "language": "en",
                "published_year": 2010,
                "category": "Health & Fitness",
                "publisher": "Crown",
                "pages": 592,
                "rating": 4.4,
            },
            {
                "title": "Born to Run",
                "authors": "Christopher McDougall",
                "isbn13": "9780307279187",
                "description": "A Hidden Tribe, Superathletes, and the Greatest Race the World Has Never Seen.",
                "language": "en",
                "published_year": 2009,
                "category": "Health & Fitness",
                "publisher": "Vintage",
                "pages": 304,
                "rating": 4.6,
            },
            # Art & Design
            {
                "title": "Steal Like an Artist",
                "authors": "Austin Kleon",
                "isbn13": "9780761169253",
                "description": "10 Things Nobody Told You About Being Creative.",
                "language": "en",
                "published_year": 2012,
                "category": "Art & Design",
                "publisher": "Workman Publishing",
                "pages": 160,
                "rating": 4.5,
            },
            {
                "title": "The Design of Everyday Things",
                "authors": "Don Norman",
                "isbn13": "9780465050659",
                "description": "The ultimate guide to human-centered design.",
                "language": "en",
                "published_year": 2013,
                "category": "Art & Design",
                "publisher": "Basic Books",
                "pages": 368,
                "rating": 4.6,
            },
            {
                "title": "Ways of Seeing",
                "authors": "John Berger",
                "isbn13": "9780140135152",
                "description": "A revolutionary look at art and perception.",
                "language": "en",
                "published_year": 1972,
                "category": "Art & Design",
                "publisher": "Penguin Books",
                "pages": 176,
                "rating": 4.4,
            },
            # Religion & Spirituality
            {
                "title": "The Power of Your Subconscious Mind",
                "authors": "Joseph Murphy",
                "isbn13": "9780735204553",
                "description": "Unlock the secrets hidden in your mind.",
                "language": "en",
                "published_year": 1963,
                "category": "Religion & Spirituality",
                "publisher": "TarcherPerigee",
                "pages": 320,
                "rating": 4.6,
            },
            {
                "title": "The Four Agreements",
                "authors": "Don Miguel Ruiz",
                "isbn13": "9781878424310",
                "description": "A Practical Guide to Personal Freedom.",
                "language": "en",
                "published_year": 1997,
                "category": "Religion & Spirituality",
                "publisher": "Amber-Allen Publishing",
                "pages": 160,
                "rating": 4.7,
            },
        ]

        books = []
        for data in books_data:
            cat_name = data.pop("category")
            data["category"] = categories.get(cat_name)
            # Generate cover URL from ISBN
            data["cover_image_url"] = self.get_cover_url(data["isbn13"])
            book = Book.objects.create(**data)
            books.append(book)
        return books

    def create_listings(self, books, bookstores):
        store_list = list(bookstores.values())

        for book in books:
            # Each book appears in 2-6 random stores
            num_stores = random.randint(2, min(6, len(store_list)))
            selected_stores = random.sample(store_list, num_stores)

            # Base price depends on book type
            if book.category and book.category.name == "Programming":
                base_price = random.randint(120000, 280000)
            elif book.category and book.category.name == "Children's Books":
                base_price = random.randint(45000, 95000)
            elif book.language == "uz":
                base_price = random.randint(35000, 85000)
            else:
                base_price = random.randint(65000, 180000)

            for store in selected_stores:
                # Price varies by store (±20%)
                price_variation = random.uniform(0.8, 1.2)
                price = int(base_price * price_variation / 1000) * 1000

                # 30% chance of discount
                original_price = None
                if random.random() < 0.3:
                    original_price = int(price * random.uniform(1.1, 1.4) / 1000) * 1000

                # Create product URL
                product_url = f"{store.base_url}/product/{book.slug}"

                BookListing.objects.create(
                    book=book,
                    bookstore=store,
                    price_uzs=Decimal(price),
                    original_price=Decimal(original_price) if original_price else None,
                    format=random.choice(["paperback", "hardcover"]),
                    availability="in_stock",
                    product_url=product_url,
                )
