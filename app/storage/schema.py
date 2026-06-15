SCHEMA_SQL = """
CREATE TABLE IF NOT EXISTS brand_profiles (
 id INTEGER PRIMARY KEY AUTOINCREMENT, name TEXT NOT NULL, description TEXT, target_customer TEXT,
 tone_keywords TEXT, writing_style TEXT, brand_values TEXT, forbidden_words TEXT, preferred_words TEXT,
 created_at TEXT NOT NULL, updated_at TEXT NOT NULL);
CREATE TABLE IF NOT EXISTS products (
 id INTEGER PRIMARY KEY AUTOINCREMENT, brand_id INTEGER, name TEXT NOT NULL, category TEXT, description TEXT,
 features TEXT, benefits TEXT, target_customer TEXT, price_range TEXT, competitors TEXT, keywords TEXT, cautions TEXT,
 created_at TEXT NOT NULL, updated_at TEXT NOT NULL, FOREIGN KEY (brand_id) REFERENCES brand_profiles(id));
CREATE TABLE IF NOT EXISTS examples (
 id INTEGER PRIMARY KEY AUTOINCREMENT, tool_type TEXT NOT NULL, brand_id INTEGER, product_id INTEGER, title TEXT,
 input_snapshot TEXT, output_markdown TEXT NOT NULL, rating TEXT DEFAULT 'good', is_favorite INTEGER DEFAULT 0,
 created_at TEXT NOT NULL, FOREIGN KEY (brand_id) REFERENCES brand_profiles(id), FOREIGN KEY (product_id) REFERENCES products(id));
CREATE TABLE IF NOT EXISTS generations (
 id INTEGER PRIMARY KEY AUTOINCREMENT, tool_type TEXT NOT NULL, brand_id INTEGER, product_id INTEGER,
 input_data TEXT, prompt_messages TEXT, output_markdown TEXT, model TEXT, feedback TEXT DEFAULT 'none', created_at TEXT NOT NULL,
 FOREIGN KEY (brand_id) REFERENCES brand_profiles(id), FOREIGN KEY (product_id) REFERENCES products(id));
CREATE TABLE IF NOT EXISTS feedbacks (
 id INTEGER PRIMARY KEY AUTOINCREMENT, generation_id INTEGER NOT NULL, rating TEXT NOT NULL, comment TEXT,
 created_at TEXT NOT NULL, FOREIGN KEY (generation_id) REFERENCES generations(id));
"""
