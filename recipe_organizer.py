import tkinter as tk
from tkinter import messagebox, ttk
import mysql.connector

# ---------------- DATABASE CONNECTION ----------------
def connect_db():
    try:
        conn = mysql.connector.connect(
            host="localhost",
            user="root",
            password="imca",
            database="recipe_db",
            auth_plugin='caching_sha2_password'
        )
    except mysql.connector.Error as err:
        if err.errno == 1049:
            try:
                conn = mysql.connector.connect(
                    host="localhost",
                    user="root",
                    password="imca",
                    auth_plugin='caching_sha2_password'
                )
                cur = conn.cursor()
                cur.execute("CREATE DATABASE IF NOT EXISTS recipe_db")
                conn.commit()
                cur.close()
                conn.close()
                conn = mysql.connector.connect(
                    host="localhost",
                    user="root",
                    password="imca",
                    database="recipe_db",
                    auth_plugin='caching_sha2_password'
                )
            except mysql.connector.Error as e:
                messagebox.showerror("DB Error", f"Error creating DB:\n{e}")
                return None
        else:
            messagebox.showerror("DB Error", f"Error connecting:\n{err}")
            return None

    try:
        cur = conn.cursor()
        cur.execute("""
            CREATE TABLE IF NOT EXISTS recipes (
                id INT PRIMARY KEY AUTO_INCREMENT,
                name VARCHAR(100),
                ingredients TEXT,
                difficulty VARCHAR(20),
                steps TEXT
            )
        """)
        conn.commit()
        cur.close()
        return conn
    except mysql.connector.Error as e:
        messagebox.showerror("DB Error", f"Error creating table:\n{e}")
        return None

def get_connection():
    try:
        return mysql.connector.connect(
            host="localhost",
            user="root",
            password="imca",
            database="recipe_db",
            auth_plugin='caching_sha2_password'
        )
    except mysql.connector.Error as e:
        messagebox.showerror("DB Error", f"Error connecting:\n{e}")
        return None

# ---------------- MAIN APP ----------------
class RecipeApp:
    def __init__(self, root):
        self.root = root
        self.root.title("🍳 Recipe Organizer")
        self.root.geometry("750x550")
        self.root.config(bg="#f5f3f0")

        # Container frame
        self.container = tk.Frame(root, bg="#f5f3f0")
        self.container.pack(fill="both", expand=True)

        # Pages
        self.home_page = tk.Frame(self.container, bg="#f5f3f0")
        self.add_page = tk.Frame(self.container, bg="#fef6e4")
        self.view_page = tk.Frame(self.container, bg="#e8f1f2")

        for frame in (self.home_page, self.add_page, self.view_page):
            frame.grid(row=0, column=0, sticky="nsew")

        self.setup_home()
        self.setup_add()
        self.setup_view()

        self.show_frame(self.home_page)

    # ---------------- HOME PAGE ----------------
    def setup_home(self):
        tk.Label(self.home_page, text="Recipe Organizer", font=("Arial", 28, "bold"), bg="#f5f3f0", fg="#5d4037").pack(pady=60)
        tk.Button(self.home_page, text="Add Recipe", width=25, height=2, bg="#ffb74d", fg="white",
                  command=lambda: self.show_frame(self.add_page)).pack(pady=15)
        tk.Button(self.home_page, text="View Recipes", width=25, height=2, bg="#4db6ac", fg="white",
                  command=lambda: [self.show_frame(self.view_page), self.load_recipes()]).pack(pady=15)

    # ---------------- ADD PAGE ----------------
    def setup_add(self):
        tk.Label(self.add_page, text="Add New Recipe", font=("Arial", 22, "bold"), bg="#fef6e4", fg="#6d4c41").pack(pady=15)
        frame = tk.Frame(self.add_page, bg="#fef6e4", bd=2, relief="groove", padx=15, pady=15)
        frame.pack(pady=10)

        tk.Label(frame, text="Name:", bg="#fef6e4").grid(row=0, column=0, sticky="w", pady=3)
        tk.Label(frame, text="Ingredients:", bg="#fef6e4").grid(row=1, column=0, sticky="nw", pady=3)
        tk.Label(frame, text="Difficulty:", bg="#fef6e4").grid(row=2, column=0, sticky="w", pady=3)
        tk.Label(frame, text="Steps:", bg="#fef6e4").grid(row=3, column=0, sticky="nw", pady=3)

        self.name_entry = tk.Entry(frame, width=50)
        self.name_entry.grid(row=0, column=1, pady=3)
        self.ingredients_text = tk.Text(frame, width=50, height=4)
        self.ingredients_text.grid(row=1, column=1, pady=3)
        self.difficulty_combo = ttk.Combobox(frame, values=["Easy", "Medium", "Hard"], width=47)
        self.difficulty_combo.grid(row=2, column=1, pady=3)
        self.steps_text = tk.Text(frame, width=50, height=5)
        self.steps_text.grid(row=3, column=1, pady=3)

        tk.Button(self.add_page, text="Save Recipe", width=20, bg="#81c784", fg="white", command=self.add_recipe).pack(pady=10)
        tk.Button(self.add_page, text="Back to Home", width=20, bg="#90a4ae", fg="white",
                  command=lambda: self.show_frame(self.home_page)).pack(pady=5)

    # ---------------- VIEW PAGE ----------------
    def setup_view(self):
        tk.Label(self.view_page, text="View Recipes", font=("Arial", 22, "bold"), bg="#e8f1f2", fg="#455a64").pack(pady=15)
        self.tree = ttk.Treeview(self.view_page, columns=("ID","Name","Difficulty"), show="headings", height=12)
        self.tree.heading("ID", text="ID")
        self.tree.heading("Name", text="Name")
        self.tree.heading("Difficulty", text="Difficulty")
        self.tree.pack(pady=10, padx=10)
        self.tree.bind("<ButtonRelease-1>", self.show_details)

        self.detail_text = tk.Text(self.view_page, width=65, height=8)
        self.detail_text.pack(pady=5)

        tk.Button(self.view_page, text="Delete Selected", width=20, bg="#e57373", fg="white", command=self.delete_recipe).pack(pady=5)
        tk.Button(self.view_page, text="Back to Home", width=20, bg="#90a4ae", fg="white", command=lambda: self.show_frame(self.home_page)).pack(pady=5)

    # ---------------- NAVIGATION ----------------
    def show_frame(self, frame):
        frame.tkraise()

    # ---------------- ADD RECIPE ----------------
    def add_recipe(self):
        name = self.name_entry.get()
        ingredients = self.ingredients_text.get("1.0", tk.END).strip()
        difficulty = self.difficulty_combo.get()
        steps = self.steps_text.get("1.0", tk.END).strip()

        if not name or not ingredients or not difficulty or not steps:
            messagebox.showwarning("Input Error", "Please fill all fields!")
            return

        conn = get_connection()
        if conn is None:
            return
        try:
            cur = conn.cursor()
            cur.execute("INSERT INTO recipes (name, ingredients, difficulty, steps) VALUES (%s,%s,%s,%s)",
                        (name, ingredients, difficulty, steps))
            conn.commit()
            cur.close()
            conn.close()
            messagebox.showinfo("Success", "Recipe added!")
            self.clear_add_fields()
        except Exception as e:
            messagebox.showerror("Error", str(e))

    def clear_add_fields(self):
        self.name_entry.delete(0, tk.END)
        self.ingredients_text.delete("1.0", tk.END)
        self.steps_text.delete("1.0", tk.END)
        self.difficulty_combo.set("")

    # ---------------- LOAD RECIPES ----------------
    def load_recipes(self):
        for row in self.tree.get_children():
            self.tree.delete(row)
        conn = get_connection()
        if conn is None:
            return
        try:
            cur = conn.cursor()
            cur.execute("SELECT id, name, difficulty FROM recipes")
            rows = cur.fetchall()
            for r in rows:
                self.tree.insert("", tk.END, values=r)
            cur.close()
            conn.close()
            self.detail_text.delete("1.0", tk.END)
        except Exception as e:
            messagebox.showerror("Error", str(e))

    # ---------------- SHOW DETAILS ----------------
    def show_details(self, event):
        selected_item = self.tree.selection()
        if not selected_item:
            return
        recipe_id = self.tree.item(selected_item)['values'][0]
        conn = get_connection()
        if conn is None:
            return
        try:
            cur = conn.cursor()
            cur.execute("SELECT ingredients, steps FROM recipes WHERE id=%s", (recipe_id,))
            row = cur.fetchone()
            cur.close()
            conn.close()
            if row:
                ingredients, steps = row
                self.detail_text.delete("1.0", tk.END)
                self.detail_text.insert(tk.END, f"Ingredients:\n{ingredients}\n\nSteps:\n{steps}")
        except Exception as e:
            messagebox.showerror("Error", str(e))

    # ---------------- DELETE RECIPE ----------------
    def delete_recipe(self):
        selected_item = self.tree.selection()
        if not selected_item:
            messagebox.showwarning("Select Error", "Please select a recipe to delete.")
            return
        recipe_id = self.tree.item(selected_item)['values'][0]
        conn = get_connection()
        if conn is None:
            return
        try:
            cur = conn.cursor()
            cur.execute("DELETE FROM recipes WHERE id=%s", (recipe_id,))
            conn.commit()
            cur.close()
            conn.close()
            messagebox.showinfo("Deleted", "Recipe deleted.")
            self.load_recipes()
        except Exception as e:
            messagebox.showerror("Error", str(e))

# ---------------- MAIN ----------------
if __name__ == "__main__":
    conn = connect_db()
    if conn:
        conn.close()
    root = tk.Tk()
    app = RecipeApp(root)
    root.mainloop()
