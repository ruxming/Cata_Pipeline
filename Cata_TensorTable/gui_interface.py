import tkinter as tk
from tkinter import ttk
import os

class SpaceVersionGUI:
    def __init__(self, root):
        self.root = root
        self.root.title("Space :version 1")
        self.root.geometry("800x600")
        self.root.configure(bg='#f0f0f0')
        
        # Create main container
        self.main_frame = tk.Frame(root, bg='#f0f0f0', padx=10, pady=10)
        self.main_frame.pack(fill=tk.BOTH, expand=True)
        
        self.create_widgets()
    
    def create_widgets(self):
        # Top section with Open Dir and Base Dir buttons
        top_frame = tk.Frame(self.main_frame, bg='#f0f0f0')
        top_frame.pack(fill=tk.X, pady=(0, 10))
        
        open_dir_btn = tk.Button(top_frame, text="Open Dir", width=12, height=2, 
                                relief=tk.RAISED, bg='white')
        open_dir_btn.pack(side=tk.LEFT, padx=(0, 10))
        
        base_dir_btn = tk.Button(top_frame, text="Base Dir", width=12, height=2, 
                                relief=tk.RAISED, bg='white')
        base_dir_btn.pack(side=tk.LEFT)
        
        # Topic row with dropdown and buttons
        topic_frame = tk.Frame(self.main_frame, bg='#f0f0f0')
        topic_frame.pack(fill=tk.X, pady=(0, 10))
        
        # Topic dropdown
        topic_var = tk.StringVar(value="Topic")
        topic_combo = ttk.Combobox(topic_frame, textvariable=topic_var, width=20, state="readonly")
        topic_combo.pack(side=tk.LEFT, padx=(0, 10))
        
        # Create and New Dir buttons
        create_btn = tk.Button(topic_frame, text="Create", width=10, height=1, 
                              relief=tk.RAISED, bg='white')
        create_btn.pack(side=tk.RIGHT, padx=(10, 0))
        
        new_dir_btn = tk.Button(topic_frame, text="New Dir", width=10, height=1, 
                               relief=tk.RAISED, bg='white')
        new_dir_btn.pack(side=tk.RIGHT)
        
        # File1 row
        file1_frame = tk.Frame(self.main_frame, bg='#f0f0f0')
        file1_frame.pack(fill=tk.X, pady=(0, 10))
        
        open_file1_btn = tk.Button(file1_frame, text="Open File1", width=12, height=1, 
                                  relief=tk.RAISED, bg='white')
        open_file1_btn.pack(side=tk.LEFT, padx=(0, 10))
        
        template_doc_word_var = tk.StringVar(value="Template_Doc_Word")
        template_doc_word_combo = ttk.Combobox(file1_frame, textvariable=template_doc_word_var, 
                                              width=20, state="readonly")
        template_doc_word_combo.pack(side=tk.LEFT, padx=(0, 10))
        
        # Copy and New Doc Word buttons
        new_doc_word_btn = tk.Button(file1_frame, text="New Doc_Word", width=12, height=1, 
                                    relief=tk.RAISED, bg='white')
        new_doc_word_btn.pack(side=tk.RIGHT, padx=(10, 0))
        
        copy_btn1 = tk.Button(file1_frame, text="Copy", width=8, height=1, 
                             relief=tk.RAISED, bg='white')
        copy_btn1.pack(side=tk.RIGHT)
        
        # File2 row
        file2_frame = tk.Frame(self.main_frame, bg='#f0f0f0')
        file2_frame.pack(fill=tk.X, pady=(0, 20))
        
        open_file2_btn = tk.Button(file2_frame, text="Open File2", width=12, height=1, 
                                  relief=tk.RAISED, bg='white')
        open_file2_btn.pack(side=tk.LEFT, padx=(0, 10))
        
        template_doc_ppt_var = tk.StringVar(value="Template_Doc_PPT")
        template_doc_ppt_combo = ttk.Combobox(file2_frame, textvariable=template_doc_ppt_var, 
                                             width=20, state="readonly")
        template_doc_ppt_combo.pack(side=tk.LEFT, padx=(0, 10))
        
        # Copy and New Doc PPT buttons
        new_doc_ppt_btn = tk.Button(file2_frame, text="New Doc_PPT", width=12, height=1, 
                                   relief=tk.RAISED, bg='white')
        new_doc_ppt_btn.pack(side=tk.RIGHT, padx=(10, 0))
        
        copy_btn2 = tk.Button(file2_frame, text="Copy", width=8, height=1, 
                             relief=tk.RAISED, bg='white')
        copy_btn2.pack(side=tk.RIGHT)
        
        # Bottom section with tabs and content area
        bottom_frame = tk.Frame(self.main_frame, bg='#f0f0f0', relief=tk.SUNKEN, bd=1)
        bottom_frame.pack(fill=tk.BOTH, expand=True)
        
        # Tab-like buttons
        tab_frame = tk.Frame(bottom_frame, bg='#e0e0e0', height=30)
        tab_frame.pack(fill=tk.X)
        tab_frame.pack_propagate(False)
        
        # Create tab buttons
        tabs = ["DataSet", "Crawl_Web", "Parse_Code", "Model App"]
        for i, tab_text in enumerate(tabs):
            if i == 0:  # First tab is selected
                tab_btn = tk.Button(tab_frame, text=tab_text, relief=tk.RAISED, 
                                   bg='white', fg='black', bd=1)
            else:
                tab_btn = tk.Button(tab_frame, text=tab_text, relief=tk.FLAT, 
                                   bg='#e0e0e0', fg='black', bd=1)
            tab_btn.pack(side=tk.LEFT, padx=1, pady=2)
        
        # Content area
        content_frame = tk.Frame(bottom_frame, bg='white', relief=tk.SUNKEN, bd=1)
        content_frame.pack(fill=tk.BOTH, expand=True, padx=2, pady=(0, 2))
        
        # Add a text widget to simulate the content area
        self.content_text = tk.Text(content_frame, bg='white', relief=tk.FLAT, bd=0)
        self.content_text.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)
        
        # Add scrollbar for content
        scrollbar = tk.Scrollbar(content_frame, orient=tk.VERTICAL, command=self.content_text.yview)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        self.content_text.config(yscrollcommand=scrollbar.set)

def main():
    root = tk.Tk()
    app = SpaceVersionGUI(root)
    root.mainloop()

if __name__ == "__main__":
    main()