import tkinter as tk
from tkinter import ttk, messagebox, simpledialog
import json
import os
from datetime import datetime
import re

class ModernContactManager:
    def __init__(self):
        self.filename = "contacts.json"
        self.contacts = []
        self.load_contacts()
        
        # Create main window
        self.root = tk.Tk()
        self.root.title("📱 Contact Book")
        self.root.geometry("900x700")
        self.root.configure(bg='#1e1e2e')
        self.root.resizable(True, True)
        
        # Configure style
        self.setup_styles()
        
        # Create main interface
        self.create_widgets()
        self.refresh_contact_list()
        
    def setup_styles(self):
        """Setup modern styling"""
        self.style = ttk.Style()
        self.style.theme_use('clam')
        
        # Define color scheme
        self.colors = {
            'bg': '#1e1e2e',
            'card_bg': '#313244',
            'accent': '#74c0fc',
            'success': '#40c057',
            'danger': '#fa5252',
            'text': '#cdd6f4',
            'text_secondary': '#a6adc8',
            'border': '#45475a'
        }
        
        # Configure styles
        self.style.configure('Title.TLabel', 
                           background=self.colors['bg'], 
                           foreground=self.colors['accent'],
                           font=('Arial', 24, 'bold'))
        
        self.style.configure('Card.TFrame',
                           background=self.colors['card_bg'],
                           relief='raised',
                           borderwidth=1)
        
        self.style.configure('Modern.TButton',
                           background=self.colors['accent'],
                           foreground='white',
                           font=('Arial', 10, 'bold'),
                           padding=(20, 10))
        
        self.style.configure('Danger.TButton',
                           background=self.colors['danger'],
                           foreground='white',
                           font=('Arial', 10, 'bold'))
        
        self.style.configure('Success.TButton',
                           background=self.colors['success'],
                           foreground='white',
                           font=('Arial', 10, 'bold'))
    
    def create_widgets(self):
        """Create the main interface"""
        # Main container
        main_frame = tk.Frame(self.root, bg=self.colors['bg'])
        main_frame.pack(fill='both', expand=True, padx=20, pady=20)
        
        # Header
        self.create_header(main_frame)
        
        # Content area with two panels
        content_frame = tk.Frame(main_frame, bg=self.colors['bg'])
        content_frame.pack(fill='both', expand=True, pady=(20, 0))
        
        # Left panel - Contact List
        self.create_contact_panel(content_frame)
        
        # Right panel - Contact Form & Actions
        self.create_action_panel(content_frame)
    
    def create_header(self, parent):
        """Create header with title and search"""
        header_frame = tk.Frame(parent, bg=self.colors['bg'])
        header_frame.pack(fill='x')
        
        # Title
        title = tk.Label(header_frame, 
                        text="📱 Contact Book",
                        font=('Arial', 24, 'bold'),
                        bg=self.colors['bg'],
                        fg=self.colors['accent'])
        title.pack(side='left')
        
        # Search area
        search_frame = tk.Frame(header_frame, bg=self.colors['bg'])
        search_frame.pack(side='right')
        
        search_label = tk.Label(search_frame, text="🔍 Search:",
                               bg=self.colors['bg'], fg=self.colors['text'],
                               font=('Arial', 12))
        search_label.pack(side='left', padx=(0, 10))
        
        self.search_var = tk.StringVar()
        self.search_var.trace('w', self.on_search)
        search_entry = tk.Entry(search_frame, textvariable=self.search_var,
                               font=('Arial', 12), width=20,
                               bg=self.colors['card_bg'], fg=self.colors['text'],
                               insertbackground=self.colors['text'])
        search_entry.pack(side='left')
    
    def create_contact_panel(self, parent):
        """Create left panel with contact list"""
        # Contact list frame
        list_frame = tk.Frame(parent, bg=self.colors['card_bg'], relief='raised', bd=2)
        list_frame.pack(side='left', fill='both', expand=True, padx=(0, 10))
        
        # List header
        list_header = tk.Frame(list_frame, bg=self.colors['card_bg'])
        list_header.pack(fill='x', padx=10, pady=10)
        
        tk.Label(list_header, text="👥 My Contacts", 
                font=('Arial', 16, 'bold'),
                bg=self.colors['card_bg'], fg=self.colors['text']).pack(side='left')
        
        self.contact_count_label = tk.Label(list_header, text="(0 contacts)",
                                           font=('Arial', 12),
                                           bg=self.colors['card_bg'], fg=self.colors['text_secondary'])
        self.contact_count_label.pack(side='right')
        
        # Contact listbox with scrollbar
        list_container = tk.Frame(list_frame, bg=self.colors['card_bg'])
        list_container.pack(fill='both', expand=True, padx=10, pady=(0, 10))
        
        scrollbar = tk.Scrollbar(list_container, bg=self.colors['card_bg'])
        scrollbar.pack(side='right', fill='y')
        
        self.contact_listbox = tk.Listbox(list_container,
                                         yscrollcommand=scrollbar.set,
                                         bg=self.colors['bg'],
                                         fg=self.colors['text'],
                                         font=('Arial', 11),
                                         selectbackground=self.colors['accent'],
                                         selectforeground='white',
                                         activestyle='none',
                                         borderwidth=0,
                                         highlightthickness=0)
        self.contact_listbox.pack(side='left', fill='both', expand=True)
        scrollbar.config(command=self.contact_listbox.yview)
        
        # Bind selection event
        self.contact_listbox.bind('<<ListboxSelect>>', self.on_contact_select)
        self.contact_listbox.bind('<Double-Button-1>', self.view_contact_details)
    
    def create_action_panel(self, parent):
        """Create right panel with actions and form"""
        # Action panel frame
        action_frame = tk.Frame(parent, bg=self.colors['card_bg'], relief='raised', bd=2)
        action_frame.pack(side='right', fill='both', expand=False, padx=(10, 0))
        action_frame.configure(width=350)
        
        # Quick Actions
        self.create_quick_actions(action_frame)
        
        # Contact Form
        self.create_contact_form(action_frame)
        
        # Action Buttons
        self.create_action_buttons(action_frame)
    
    def create_quick_actions(self, parent):
        """Create quick action buttons"""
        actions_frame = tk.Frame(parent, bg=self.colors['card_bg'])
        actions_frame.pack(fill='x', padx=15, pady=15)
        
        tk.Label(actions_frame, text="⚡ Quick Actions",
                font=('Arial', 14, 'bold'),
                bg=self.colors['card_bg'], fg=self.colors['text']).pack(anchor='w', pady=(0, 10))
        
        # Quick action buttons
        quick_buttons_frame = tk.Frame(actions_frame, bg=self.colors['card_bg'])
        quick_buttons_frame.pack(fill='x')
        
        ttk.Button(quick_buttons_frame, text="➕ Add New",
                  style='Success.TButton',
                  command=self.show_add_form).pack(side='left', padx=(0, 5))
        
        ttk.Button(quick_buttons_frame, text="📊 View All",
                  style='Modern.TButton',
                  command=self.view_all_contacts).pack(side='left', padx=5)
        
        ttk.Button(quick_buttons_frame, text="🔄 Refresh",
                  style='Modern.TButton',
                  command=self.refresh_contact_list).pack(side='right')
    
    def create_contact_form(self, parent):
        """Create contact form"""
        form_frame = tk.Frame(parent, bg=self.colors['card_bg'])
        form_frame.pack(fill='x', padx=15, pady=15)
        
        self.form_title = tk.Label(form_frame, text="📝 Contact Form",
                                  font=('Arial', 14, 'bold'),
                                  bg=self.colors['card_bg'], fg=self.colors['text'])
        self.form_title.pack(anchor='w', pady=(0, 10))
        
        # Form fields
        self.form_vars = {}
        fields = [
            ('name', '👤 Name *', True),
            ('phone', '📞 Phone *', True),
            ('email', '📧 Email', False),
            ('address', '🏠 Address', False)
        ]
        
        for field, label, required in fields:
            field_frame = tk.Frame(form_frame, bg=self.colors['card_bg'])
            field_frame.pack(fill='x', pady=5)
            
            tk.Label(field_frame, text=label,
                    font=('Arial', 10),
                    bg=self.colors['card_bg'], fg=self.colors['text']).pack(anchor='w')
            
            if field == 'address':
                self.form_vars[field] = tk.StringVar()
                entry = tk.Text(field_frame, height=3, font=('Arial', 10),
                               bg=self.colors['bg'], fg=self.colors['text'],
                               insertbackground=self.colors['text'])
                entry.pack(fill='x', pady=(2, 0))
                entry.bind('<KeyRelease>', lambda e, f=field: self.update_text_var(f, e.widget.get('1.0', 'end-1c')))
                setattr(self, f'{field}_text', entry)
            else:
                self.form_vars[field] = tk.StringVar()
                entry = tk.Entry(field_frame, textvariable=self.form_vars[field],
                                font=('Arial', 10),
                                bg=self.colors['bg'], fg=self.colors['text'],
                                insertbackground=self.colors['text'])
                entry.pack(fill='x', pady=(2, 0))
        
        # Mode indicator
        self.mode_label = tk.Label(form_frame, text="Mode: Add New Contact",
                                  font=('Arial', 9, 'italic'),
                                  bg=self.colors['card_bg'], fg=self.colors['text_secondary'])
        self.mode_label.pack(anchor='w', pady=(10, 0))
    
    def create_action_buttons(self, parent):
        """Create action buttons"""
        button_frame = tk.Frame(parent, bg=self.colors['card_bg'])
        button_frame.pack(fill='x', padx=15, pady=15)
        
        # Primary actions
        primary_frame = tk.Frame(button_frame, bg=self.colors['card_bg'])
        primary_frame.pack(fill='x', pady=(0, 10))
        
        self.save_button = ttk.Button(primary_frame, text="💾 Save Contact",
                                     style='Success.TButton',
                                     command=self.save_contact)
        self.save_button.pack(side='left', fill='x', expand=True, padx=(0, 5))
        
        self.cancel_button = ttk.Button(primary_frame, text="❌ Cancel",
                                       style='Modern.TButton',
                                       command=self.clear_form)
        self.cancel_button.pack(side='right', fill='x', expand=True, padx=(5, 0))
        
        # Secondary actions
        secondary_frame = tk.Frame(button_frame, bg=self.colors['card_bg'])
        secondary_frame.pack(fill='x')
        
        ttk.Button(secondary_frame, text="✏️ Edit Selected",
                  style='Modern.TButton',
                  command=self.edit_selected_contact).pack(side='left', fill='x', expand=True, padx=(0, 5))
        
        ttk.Button(secondary_frame, text="🗑️ Delete Selected",
                  style='Danger.TButton',
                  command=self.delete_selected_contact).pack(side='right', fill='x', expand=True, padx=(5, 0))
    
    def update_text_var(self, field, value):
        """Update text variable for text widgets"""
        self.form_vars[field].set(value)
    
    def load_contacts(self):
        """Load contacts from JSON file"""
        try:
            if os.path.exists(self.filename):
                with open(self.filename, 'r') as file:
                    data = json.load(file)
                    self.contacts = data
        except (json.JSONDecodeError, FileNotFoundError):
            self.contacts = []
    
    def save_contacts(self):
        """Save contacts to JSON file"""
        try:
            with open(self.filename, 'w') as file:
                json.dump(self.contacts, file, indent=2)
            return True
        except Exception as e:
            messagebox.showerror("Error", f"Failed to save contacts: {e}")
            return False
    
    def refresh_contact_list(self):
        """Refresh the contact list display"""
        self.contact_listbox.delete(0, tk.END)
        
        for contact in self.contacts:
            display_text = f"👤 {contact['name']} | 📞 {contact['phone']}"
            self.contact_listbox.insert(tk.END, display_text)
        
        # Update contact count
        count = len(self.contacts)
        self.contact_count_label.config(text=f"({count} contact{'s' if count != 1 else ''})")
    
    def on_search(self, *args):
        """Handle search functionality"""
        query = self.search_var.get().lower()
        
        if not query:
            self.refresh_contact_list()
            return
        
        # Filter contacts
        self.contact_listbox.delete(0, tk.END)
        
        for i, contact in enumerate(self.contacts):
            if (query in contact['name'].lower() or 
                query in contact['phone'] or 
                query in contact.get('email', '').lower()):
                display_text = f"👤 {contact['name']} | 📞 {contact['phone']}"
                self.contact_listbox.insert(tk.END, display_text)
    
    def on_contact_select(self, event):
        """Handle contact selection"""
        selection = self.contact_listbox.curselection()
        if not selection:
            return
        
        # Get the actual contact from filtered list
        selected_text = self.contact_listbox.get(selection[0])
        phone = selected_text.split('📞 ')[1]
        
        # Find the contact
        for contact in self.contacts:
            if contact['phone'] == phone:
                self.populate_form(contact)
                break
    
    def populate_form(self, contact):
        """Populate form with contact data"""
        self.form_vars['name'].set(contact['name'])
        self.form_vars['phone'].set(contact['phone'])
        self.form_vars['email'].set(contact.get('email', ''))
        
        # Handle address text widget
        self.address_text.delete('1.0', tk.END)
        self.address_text.insert('1.0', contact.get('address', ''))
        self.form_vars['address'].set(contact.get('address', ''))
        
        self.mode_label.config(text="Mode: Edit Contact")
        self.save_button.config(text="💾 Update Contact")
    
    def clear_form(self):
        """Clear the form"""
        for var in self.form_vars.values():
            var.set('')
        
        self.address_text.delete('1.0', tk.END)
        self.mode_label.config(text="Mode: Add New Contact")
        self.save_button.config(text="💾 Save Contact")
        
        # Clear selection
        self.contact_listbox.selection_clear(0, tk.END)
    
    def show_add_form(self):
        """Show form for adding new contact"""
        self.clear_form()
        self.mode_label.config(text="Mode: Add New Contact")
    
    def save_contact(self):
        """Save or update contact"""
        # Get form data
        name = self.form_vars['name'].get().strip()
        phone = self.form_vars['phone'].get().strip()
        email = self.form_vars['email'].get().strip()
        address = self.form_vars['address'].get().strip()
        
        # Validation
        if not name or not phone:
            messagebox.showerror("Error", "Name and Phone are required!")
            return
        
        # Email validation
        if email and not re.match(r'^[\w\.-]+@[\w\.-]+\.\w+$', email):
            messagebox.showerror("Error", "Please enter a valid email address!")
            return
        
        # Check if updating or adding
        is_update = self.mode_label.cget('text') == "Mode: Edit Contact"
        
        if is_update:
            # Update existing contact
            selection = self.contact_listbox.curselection()
            if not selection:
                messagebox.showerror("Error", "Please select a contact to update!")
                return
            
            selected_text = self.contact_listbox.get(selection[0])
            old_phone = selected_text.split('📞 ')[1]
            
            # Find and update contact
            for contact in self.contacts:
                if contact['phone'] == old_phone:
                    # Check for duplicate phone (if phone changed)
                    if phone != old_phone and any(c['phone'] == phone for c in self.contacts):
                        messagebox.showerror("Error", "Phone number already exists!")
                        return
                    
                    contact['name'] = name
                    contact['phone'] = phone
                    contact['email'] = email
                    contact['address'] = address
                    contact['updated_date'] = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
                    break
            
            messagebox.showinfo("Success", "Contact updated successfully! ✅")
        else:
            # Add new contact
            if any(contact['phone'] == phone for contact in self.contacts):
                messagebox.showerror("Error", "Phone number already exists!")
                return
            
            new_contact = {
                'name': name,
                'phone': phone,
                'email': email,
                'address': address,
                'created_date': datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            }
            
            self.contacts.append(new_contact)
            messagebox.showinfo("Success", "Contact added successfully! ✅")
        
        # Save and refresh
        self.save_contacts()
        self.refresh_contact_list()
        self.clear_form()
    
    def edit_selected_contact(self):
        """Edit selected contact"""
        selection = self.contact_listbox.curselection()
        if not selection:
            messagebox.showwarning("Warning", "Please select a contact to edit!")
            return
        
        # Contact is already populated in form due to selection event
        pass
    
    def delete_selected_contact(self):
        """Delete selected contact"""
        selection = self.contact_listbox.curselection()
        if not selection:
            messagebox.showwarning("Warning", "Please select a contact to delete!")
            return
        
        selected_text = self.contact_listbox.get(selection[0])
        phone = selected_text.split('📞 ')[1]
        
        # Find contact name for confirmation
        contact_name = ""
        for contact in self.contacts:
            if contact['phone'] == phone:
                contact_name = contact['name']
                break
        
        # Confirm deletion
        if messagebox.askyesno("Confirm Delete", 
                              f"Are you sure you want to delete '{contact_name}'?"):
            # Delete contact
            self.contacts = [c for c in self.contacts if c['phone'] != phone]
            self.save_contacts()
            self.refresh_contact_list()
            self.clear_form()
            messagebox.showinfo("Success", "Contact deleted successfully! 🗑️")
    
    def view_contact_details(self, event=None):
        """View detailed contact information"""
        selection = self.contact_listbox.curselection()
        if not selection:
            return
        
        selected_text = self.contact_listbox.get(selection[0])
        phone = selected_text.split('📞 ')[1]
        
        # Find contact
        for contact in self.contacts:
            if contact['phone'] == phone:
                # Create detail window
                detail_window = tk.Toplevel(self.root)
                detail_window.title(f"Contact Details - {contact['name']}")
                detail_window.geometry("400x500")
                detail_window.configure(bg=self.colors['bg'])
                
                # Contact card
                card_frame = tk.Frame(detail_window, bg=self.colors['card_bg'], relief='raised', bd=2)
                card_frame.pack(fill='both', expand=True, padx=20, pady=20)
                
                # Header
                header_frame = tk.Frame(card_frame, bg=self.colors['accent'])
                header_frame.pack(fill='x')
                
                tk.Label(header_frame, text=f"👤 {contact['name']}",
                        font=('Arial', 18, 'bold'), bg=self.colors['accent'],
                        fg='white').pack(pady=15)
                
                # Details
                details_frame = tk.Frame(card_frame, bg=self.colors['card_bg'])
                details_frame.pack(fill='both', expand=True, padx=20, pady=20)
                
                details = [
                    ('📞 Phone:', contact['phone']),
                    ('📧 Email:', contact.get('email', 'Not provided')),
                    ('🏠 Address:', contact.get('address', 'Not provided')),
                    ('📅 Added:', contact.get('created_date', 'Unknown')),
                    ('🔄 Updated:', contact.get('updated_date', 'Never'))
                ]
                
                for label, value in details:
                    detail_frame = tk.Frame(details_frame, bg=self.colors['card_bg'])
                    detail_frame.pack(fill='x', pady=8)
                    
                    tk.Label(detail_frame, text=label, font=('Arial', 12, 'bold'),
                            bg=self.colors['card_bg'], fg=self.colors['accent']).pack(anchor='w')
                    
                    tk.Label(detail_frame, text=value, font=('Arial', 11),
                            bg=self.colors['card_bg'], fg=self.colors['text']).pack(anchor='w')
                
                # Close button
                ttk.Button(card_frame, text="✅ Close", style='Modern.TButton',
                          command=detail_window.destroy).pack(pady=10)
                
                break
    
    def view_all_contacts(self):
        """Show all contacts in a summary view"""
        if not self.contacts:
            messagebox.showinfo("Info", "No contacts found!")
            return
        
        summary_window = tk.Toplevel(self.root)
        summary_window.title("All Contacts Summary")
        summary_window.geometry("600x400")
        summary_window.configure(bg=self.colors['bg'])
        
        # Create treeview for better display
        tree_frame = tk.Frame(summary_window, bg=self.colors['bg'])
        tree_frame.pack(fill='both', expand=True, padx=20, pady=20)
        
        columns = ('Name', 'Phone', 'Email')
        tree = ttk.Treeview(tree_frame, columns=columns, show='headings', height=15)
        
        # Define headings
        tree.heading('Name', text='👤 Name')
        tree.heading('Phone', text='📞 Phone')
        tree.heading('Email', text='📧 Email')
        
        # Configure column widths
        tree.column('Name', width=180)
        tree.column('Phone', width=150)
        tree.column('Email', width=200)
        
        # Add contacts to tree
        for contact in self.contacts:
            tree.insert('', tk.END, values=(
                contact['name'],
                contact['phone'],
                contact.get('email', 'Not provided')
            ))
        
        # Add scrollbar
        scrollbar = ttk.Scrollbar(tree_frame, orient='vertical', command=tree.yview)
        tree.configure(yscrollcommand=scrollbar.set)
        
        tree.pack(side='left', fill='both', expand=True)
        scrollbar.pack(side='right', fill='y')
        
        # Close button
        ttk.Button(summary_window, text="✅ Close", style='Modern.TButton',
                  command=summary_window.destroy).pack(pady=10)
    
    def run(self):
        """Run the application"""
        self.root.mainloop()

if __name__ == "__main__":
    app = ModernContactManager()
    app.run()