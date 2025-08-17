import kivy
from kivy.app import App
from kivy.lang import Builder
from kivy.uix.screenmanager import Screen, ScreenManager
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.label import Label
from kivy.uix.textinput import TextInput
from kivy.uix.button import Button
from kivy.uix.popup import Popup
from kivy.uix.tabbedpanel import TabbedPanel, TabbedPanelItem
from kivy.metrics import dp
from kivy.core.window import Window
from kivy.uix.scrollview import ScrollView
from kivy.uix.gridlayout import GridLayout
from kivy.uix.togglebutton import ToggleButton
from kivy.uix.image import Image
from kivy.uix.modalview import ModalView
from kivy.animation import Animation
from datetime import datetime

# Import your database and utility functions
import admin_db
import utils

# Set window size for desktop development
Window.size = (400, 700)

# Initialize database tables on start
admin_db.create_tables()

# Global variables
LOGGED_IN_ADMIN_ID = None
LOGGED_IN_ADMIN_NAME = None
ADMIN_OTP = None

class MainScreen(Screen):
    def show_messages_popup(self):
        self.manager.get_screen("dashboard").show_messages_popup()

    def show_popup(self, message):
        utils.popup_message("Info", message)

class LoginScreen(Screen):
    def do_login(self):
        global LOGGED_IN_ADMIN_ID, LOGGED_IN_ADMIN_NAME
        login_input = self.ids.name_input.text
        password = self.ids.password_input_box.ids.password_field.text

        if not login_input or not password:
            utils.popup_message("Login Error", "Login ID and password are required.")
            return

        admin = admin_db.get_admin_by_id_or_name(login_input)
        if admin and admin[4] == password:
            LOGGED_IN_ADMIN_ID = admin[0]
            LOGGED_IN_ADMIN_NAME = admin[1]
            self.manager.get_screen("dashboard").load_all_data()
            self.manager.current = "dashboard"
        else:
            utils.popup_message("Login Error", "Invalid Login ID or password.")

class ForgotPasswordScreen(Screen):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.otp_sent = None
        self.admin_id_to_change = None

    def send_otp(self):
        admin_id = self.ids.admin_id_input.text
        admin = admin_db.get_admin_by_id_or_name(admin_id)
        if admin:
            global ADMIN_OTP
            ADMIN_OTP = utils.send_otp(admin[2]) # Send to admin's phone
            self.otp_sent = ADMIN_OTP
            self.admin_id_to_change = admin[0]
            utils.popup_message("OTP Sent", "A simulated OTP has been sent.")
        else:
            utils.popup_message("Error", "Admin ID or Name not found.")

    def change_password(self):
        entered_otp = self.ids.otp_input.text
        new_password = self.ids.new_password_input_box.ids.password_field.text

        if not self.admin_id_to_change:
            utils.popup_message("Error", "Please send OTP first.")
            return

        if not utils.is_valid_password(new_password):
            utils.popup_message("Invalid Password", "Password must be at least 8 characters long and contain a digit, a letter, and a special character.")
            return

        if entered_otp == self.otp_sent:
            admin_data = admin_db.get_admin_by_id_or_name(self.admin_id_to_change)
            admin_db.update_admin_password(self.admin_id_to_change, new_password)
            utils.popup_message("Success", "Password has been changed.")
            self.manager.current = "login"
        else:
            utils.popup_message("Error", "Incorrect OTP.")

class CreateAdminScreen(Screen):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.otp_sent = None

    def send_otp_to_phone(self):
        global ADMIN_OTP
        # Simulate OTP sending to a predefined admin number
        ADMIN_OTP = utils.send_otp(utils.ADMIN_PHONE_NUMBER)
        self.otp_sent = ADMIN_OTP
        utils.popup_message("OTP Sent", f"A simulated OTP has been sent to {utils.ADMIN_PHONE_NUMBER}.")

    def resend_otp(self):
        self.send_otp_to_phone()

    def submit_admin(self):
        admin_id = self.ids.admin_id_input.text
        name = self.ids.name_input.text
        phone = self.ids.phone_input.text
        email = self.ids.email_input.text
        password = self.ids.password_input_box.ids.password_field.text
        entered_otp = self.ids.otp_input.text

        if not all([admin_id, name, phone, email, password, entered_otp]):
            utils.popup_message("Error", "All fields are required.")
            return

        if admin_db.get_admin_by_id_or_name(admin_id):
            utils.popup_message("Error", "Admin ID or name already exists.")
            return

        if not utils.is_valid_password(password):
            utils.popup_message("Invalid Password", "Password must be at least 8 characters long and contain a digit, a letter, and a special character.")
            return

        if entered_otp == self.otp_sent:
            admin_db.add_admin(admin_id, name, phone, email, password)
            utils.popup_message("Success", "Admin account created successfully.")
            self.manager.current = "login"
        else:
            utils.popup_message("Error", "Incorrect OTP.")

class AdminDashboardScreen(Screen):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.bind(on_pre_enter=self.on_enter)
    
    def on_enter(self, *args):
        self.load_all_data()

    def logout(self):
        global LOGGED_IN_ADMIN_ID, LOGGED_IN_ADMIN_NAME
        LOGGED_IN_ADMIN_ID = None
        LOGGED_IN_ADMIN_NAME = None
        self.manager.current = "login"

    def show_messages_popup(self):
        content = BoxLayout(orientation='vertical', padding=dp(10), spacing=dp(10))
        content.add_widget(Label(text="Messages", font_size='20sp', size_hint_y=None, height=dp(40)))

        scroll_view = ScrollView(size_hint=(1, 1))
        messages_grid = GridLayout(cols=1, spacing=dp(5), size_hint_y=None, padding=dp(5))
        messages_grid.bind(minimum_height=messages_grid.setter('height'))
        
        messages = admin_db.get_all_messages()
        if messages:
            for message in messages:
                message_text = f"From: {message[1]}\nContent: {message[2]}\nDate: {message[3]}"
                msg_label = Label(text=message_text, size_hint_y=None, height=dp(80), text_size=(Window.width * 0.8 - dp(30), None), 
                                  halign='left', valign='top', markup=True)
                messages_grid.add_widget(msg_label)
        else:
            messages_grid.add_widget(Label(text="No messages yet."))

        scroll_view.add_widget(messages_grid)
        content.add_widget(scroll_view)

        close_button = Button(text="Close", size_hint_y=None, height=dp(40))
        content.add_widget(close_button)

        popup = Popup(title="Messages", content=content, size_hint=(0.9, 0.9))
        close_button.bind(on_release=popup.dismiss)
        popup.open()

    def show_profile_details(self):
        profile_content = BoxLayout(orientation='vertical', padding=dp(20), spacing=dp(15))
        profile_content.add_widget(Label(text="Profile Details", font_size='24sp', size_hint_y=None, height=dp(40)))

        admin = admin_db.get_admin_by_id_or_name(LOGGED_IN_ADMIN_ID)
        if admin:
            profile_content.add_widget(Label(text=f"ID: {admin[0]}", halign='left', size_hint_y=None, height=dp(30)))
            profile_content.add_widget(Label(text=f"Name: {admin[1]}", halign='left', size_hint_y=None, height=dp(30)))
            profile_content.add_widget(Label(text=f"Phone: {admin[2]}", halign='left', size_hint_y=None, height=dp(30)))
            profile_content.add_widget(Label(text=f"Email: {admin[3]}", halign='left', size_hint_y=None, height=dp(30)))

        profile_content.add_widget(Label(text="Update Password", halign='left', font_size='20sp', size_hint_y=None, height=dp(40)))
        new_password_input = TextInput(hint_text="New Password", password=True, multiline=False, size_hint_y=None, height=dp(40))
        profile_content.add_widget(new_password_input)
        
        def update_password(instance):
            new_password = new_password_input.text
            if new_password and utils.is_valid_password(new_password):
                admin_db.update_admin_password(LOGGED_IN_ADMIN_ID, new_password)
                utils.popup_message("Success", "Password updated successfully.")
                profile_popup.dismiss()
            else:
                utils.popup_message("Error", "Invalid password format. Please try again.")

        update_btn = Button(text="Update", size_hint_y=None, height=dp(40), on_release=update_password)
        profile_content.add_widget(update_btn)

        close_btn = Button(text="Close", size_hint_y=None, height=dp(40), on_release=lambda x: profile_popup.dismiss())
        profile_content.add_widget(close_btn)

        profile_popup = ModalView(size_hint=(0.9, 0.9))
        profile_popup.add_widget(profile_content)
        profile_popup.open()

    def show_create_user_popup(self,instance):
        content = BoxLayout(orientation='vertical', padding=dp(10), spacing=dp(10))
        content.add_widget(Label(text="Create New User", font_size='20sp', size_hint_y=None, height=dp(40)))

        user_emp_id_input = TextInput(hint_text=" emp_id", size_hint_y=None, height=dp(40))
        user_name_input = TextInput(hint_text="User Name", size_hint_y=None, height=dp(40))
        user_phone_input = TextInput(hint_text="User Phone Number", size_hint_y=None, height=dp(40))
        user_email_input = TextInput(hint_text="User Mail ID", size_hint_y=None, height=dp(40))
        user_address_input = TextInput(hint_text="User Address (Optional)", size_hint_y=None, height=dp(40))
        user_blood_input = TextInput(hint_text="User Blood Group (Optional)", size_hint_y=None, height=dp(40))
        user_password_input = TextInput(hint_text="Enter Password", size_hint_y=None, height=dp(40))

        content.add_widget(user_emp_id_input)
        content.add_widget(user_name_input)
        content.add_widget(user_phone_input)
        content.add_widget(user_email_input)
        content.add_widget(user_address_input)
        content.add_widget(user_blood_input)
        content.add_widget(user_password_input)

        def create_user(instance):
            emp_id = user_emp_id_input.text.strip()
            name = user_name_input.text.strip()
            phone = user_phone_input.text.strip()
            email = user_email_input.text.strip()
            address = user_address_input.text.strip()
            blood_group = user_blood_input.text.strip()
            password = user_password_input.text.strip()

            if not emp_id or not name or not phone or not email or not password:
                utils.popup_message("Error", "Emp ID, Name, Phone, Email, and Password are required.")
                return

            admin_db.add_user(emp_id, name, phone, email, address, blood_group, password)
            utils.popup_message("Success", "User created successfully.")

            # Refresh the users table if the popup is still open
            if hasattr(self, 'table_content'):
                self.load_users_table(self.table_content.parent)

            popup.dismiss()

        buttons = BoxLayout(size_hint_y=None, height=dp(40), spacing=dp(10))
        buttons.add_widget(Button(text="Create", on_release=create_user))
        buttons.add_widget(Button(text="Cancel", on_release=lambda x: popup.dismiss()))
        content.add_widget(buttons)

        popup = Popup(title="Create User", content=content, size_hint=(0.9, 0.9))
        popup.open()


    def show_employee_details(self):
        emp_details_content = BoxLayout(orientation='vertical', padding=dp(20), spacing=dp(15))
        emp_details_content.add_widget(Label(text="Employee Details", font_size='24sp', size_hint_y=None, height=dp(40)))
        
        button_layout = BoxLayout(size_hint_y=None, height=dp(60), spacing=dp(20), padding=dp(10))
        users_btn = Button(text="Users", on_release=lambda x: self.load_users_table(emp_details_content))
        admins_btn = Button(text="Admins", on_release=lambda x: self.load_admins_table(emp_details_content))
        create_user_btn = Button(text="Create User", on_release=self.show_create_user_popup)
        button_layout.add_widget(users_btn)
        button_layout.add_widget(admins_btn)
        button_layout.add_widget(create_user_btn)
        emp_details_content.add_widget(button_layout)
        
        self.table_container = ScrollView()
        self.table_content = GridLayout(cols=1, size_hint_y=None, spacing=dp(5), padding=dp(5))
        self.table_content.bind(minimum_height=self.table_content.setter('height'))
        self.table_container.add_widget(self.table_content)
        emp_details_content.add_widget(self.table_container)

        self.load_users_table(emp_details_content)

        close_btn = Button(text="Close", size_hint_y=None, height=dp(40))
        emp_details_content.add_widget(close_btn)

        emp_popup = ModalView(size_hint=(0.9, 0.9))
        emp_popup.add_widget(emp_details_content)
        close_btn.bind(on_release=emp_popup.dismiss)
        emp_popup.open()
        
    def load_users_table(self, parent_widget):
        self.table_content.clear_widgets()
        users = admin_db.get_all_users()
        # Header
        header = BoxLayout(size_hint_y=None, height=dp(40), spacing=dp(5), padding=dp(5), background_color=(0.1, 0.5, 0.8, 1))
        header.add_widget(Label(text="Emp ID", size_hint_x=0.2, bold=True))
        header.add_widget(Label(text="Name", size_hint_x=0.3, bold=True))
        header.add_widget(Label(text="Phone", size_hint_x=0.25, bold=True))
        header.add_widget(Label(text="Actions", size_hint_x=0.25, bold=True))
        self.table_content.add_widget(header)

        for user in users:
            box = BoxLayout(size_hint_y=None, height=dp(60), spacing=dp(5), padding=dp(5))
            box.add_widget(Label(text=user[0], size_hint_x=0.2))
            box.add_widget(Label(text=user[1], size_hint_x=0.3))
            box.add_widget(Label(text=user[2], size_hint_x=0.25))
            
            buttons_box = BoxLayout(size_hint_x=0.25, spacing=dp(5))
            edit_btn = Button(text="Edit", on_release=lambda x, uid=user[0]: self.edit_user_popup(uid))
            delete_btn = Button(text="Delete", on_release=lambda x, uid=user[0]: self.delete_user_popup(uid))
            buttons_box.add_widget(edit_btn)
            buttons_box.add_widget(delete_btn)
            
            box.add_widget(buttons_box)
            self.table_content.add_widget(box)

    def load_admins_table(self, parent_widget):
        self.table_content.clear_widgets()
        admins = admin_db.get_all_admins()
        # Header
        header = BoxLayout(size_hint_y=None, height=dp(40), spacing=dp(5), padding=dp(5), background_color=(0.1, 0.5, 0.8, 1))
        header.add_widget(Label(text="Admin ID", size_hint_x=0.2, bold=True))
        header.add_widget(Label(text="Name", size_hint_x=0.3, bold=True))
        header.add_widget(Label(text="Phone", size_hint_x=0.25, bold=True))
        header.add_widget(Label(text="Actions", size_hint_x=0.25, bold=True))
        self.table_content.add_widget(header)

        for admin in admins:
            box = BoxLayout(size_hint_y=None, height=dp(60), spacing=dp(5), padding=dp(5))
            box.add_widget(Label(text=admin[0], size_hint_x=0.2))
            box.add_widget(Label(text=admin[1], size_hint_x=0.3))
            box.add_widget(Label(text=admin[2], size_hint_x=0.25))
            
            buttons_box = BoxLayout(size_hint_x=0.25, spacing=dp(5))
            edit_btn = Button(text="Edit", on_release=lambda x, aid=admin[0]: self.edit_admin_popup(aid))
            delete_btn = Button(text="Delete", on_release=lambda x, aid=admin[0]: self.delete_admin_popup(aid))
            buttons_box.add_widget(edit_btn)
            buttons_box.add_widget(delete_btn)
            
            box.add_widget(buttons_box)
            self.table_content.add_widget(box)


    def edit_user_popup(self, emp_id):
        user = admin_db.get_user(emp_id)
        if not user: return

        content = BoxLayout(orientation='vertical', padding=dp(10), spacing=dp(10))
        name_input = TextInput(text=user[1], hint_text="Name", size_hint_y=None, height=dp(40))
        phone_input = TextInput(text=user[2], hint_text="Phone", size_hint_y=None, height=dp(40))
        email_input = TextInput(text=user[3], hint_text="Email", size_hint_y=None, height=dp(40))
        address_input = TextInput(text=user[4], hint_text="Address", size_hint_y=None, height=dp(40))
        
        content.add_widget(name_input)
        content.add_widget(phone_input)
        content.add_widget(email_input)
        content.add_widget(address_input)
        
        def save_changes(instance):
            admin_db.update_user(emp_id, name_input.text, phone_input.text, email_input.text, address_input.text)
            self.load_users_table(self.table_content.parent)
            utils.popup_message("Success", "User updated.")
            popup.dismiss()

        buttons = BoxLayout(size_hint_y=None, height=dp(40), spacing=dp(10))
        buttons.add_widget(Button(text="Save", on_release=save_changes))
        buttons.add_widget(Button(text="Cancel", on_release=lambda x: popup.dismiss()))
        content.add_widget(buttons)
        
        popup = Popup(title=f"Edit User {emp_id}", content=content, size_hint=(0.8, 0.8))
        popup.open()

    def delete_user_popup(self, emp_id):
        def do_delete(instance):
            admin_db.delete_user(emp_id)
            self.load_users_table(self.table_content.parent)
            utils.popup_message("Success", "User deleted.")
            popup.dismiss()
        
        content = BoxLayout(orientation='vertical', padding=dp(10), spacing=dp(10))
        content.add_widget(Label(text=f"Are you sure you want to delete user {emp_id}?"))
        buttons = BoxLayout(size_hint_y=None, height=dp(40), spacing=dp(10))
        buttons.add_widget(Button(text="Yes", on_release=do_delete))
        buttons.add_widget(Button(text="No", on_release=lambda x: popup.dismiss()))
        content.add_widget(buttons)

        popup = Popup(title="Confirm Delete", content=content, size_hint=(0.7, 0.4))
        popup.open()

    def edit_admin_popup(self, admin_id):
        admin = admin_db.get_admin_by_id_or_name(admin_id)
        if not admin: return

        content = BoxLayout(orientation='vertical', padding=dp(10), spacing=dp(10))
        name_input = TextInput(text=admin[1], hint_text="Name", size_hint_y=None, height=dp(40))
        phone_input = TextInput(text=admin[2], hint_text="Phone", size_hint_y=None, height=dp(40))
        email_input = TextInput(text=admin[3], hint_text="Email", size_hint_y=None, height=dp(40))
        
        content.add_widget(name_input)
        content.add_widget(phone_input)
        content.add_widget(email_input)
        
        def save_changes(instance):
            admin_db.update_admin(admin_id, name_input.text, phone_input.text, email_input.text, admin[4])
            self.load_admins_table(self.table_content.parent)
            utils.popup_message("Success", "Admin updated.")
            popup.dismiss()

        buttons = BoxLayout(size_hint_y=None, height=dp(40), spacing=dp(10))
        buttons.add_widget(Button(text="Save", on_release=save_changes))
        buttons.add_widget(Button(text="Cancel", on_release=lambda x: popup.dismiss()))
        content.add_widget(buttons)
        
        popup = Popup(title=f"Edit Admin {admin_id}", content=content, size_hint=(0.8, 0.8))
        popup.open()

    def delete_admin_popup(self, admin_id):
        def do_delete(instance):
            admin_db.delete_admin(admin_id)
            self.load_admins_table(self.table_content.parent)
            utils.popup_message("Success", "Admin deleted.")
            popup.dismiss()
        
        content = BoxLayout(orientation='vertical', padding=dp(10), spacing=dp(10))
        content.add_widget(Label(text=f"Are you sure you want to delete admin {admin_id}?"))
        buttons = BoxLayout(size_hint_y=None, height=dp(40), spacing=dp(10))
        buttons.add_widget(Button(text="Yes", on_release=do_delete))
        buttons.add_widget(Button(text="No", on_release=lambda x: popup.dismiss()))
        content.add_widget(buttons)

        popup = Popup(title="Confirm Delete", content=content, size_hint=(0.7, 0.4))
        popup.open()

    def load_all_data(self):
        self.load_attendance()
        self.load_allowances()
        self.load_messages()
        self.load_mills()
        self.load_projects()

    def load_attendance(self):
        self.ids.attendance_list.clear_widgets()
        attendance = admin_db.get_all_attendance()
        self._display_attendance(attendance)

    def apply_attendance_filters(self):
        date = self.ids.filter_date.text
        emp_id = self.ids.filter_emp_id.text
        project = self.ids.filter_project.text
        mill_name = self.ids.filter_mill.text
        
        attendance = admin_db.filter_attendance(date, emp_id, project, mill_name)
        self.ids.attendance_list.clear_widgets()
        self._display_attendance(attendance)

    def _display_attendance(self, attendance):
            self.ids.attendance_list.clear_widgets()

            # Table Header
            header = BoxLayout(size_hint_y=None, height=dp(40), spacing=dp(5), padding=dp(5))
            header.add_widget(Label(text="Date", bold=True, size_hint_x=0.2))
            header.add_widget(Label(text="Emp ID", bold=True, size_hint_x=0.15))
            header.add_widget(Label(text="Name", bold=True, size_hint_x=0.2))
            header.add_widget(Label(text="Mill", bold=True, size_hint_x=0.25))
            header.add_widget(Label(text="Project", bold=True, size_hint_x=0.25))
            header.add_widget(Label(text="Check-in", bold=True, size_hint_x=0.25))
            header.add_widget(Label(text="Check-out", bold=True, size_hint_x=0.25))
            self.ids.attendance_list.add_widget(header)

            if not attendance:
                self.ids.attendance_list.add_widget(Label(text="No attendance records found.", size_hint_y=None, height=dp(40)))
                return

            for record in attendance:
                box = BoxLayout(size_hint_y=None, height=dp(40), spacing=dp(5), padding=dp(5))
                
                # ATTENTION: Corrected indexing to match the header and database query
                box.add_widget(Label(text=record[0], size_hint_x=0.2))   # Date
                box.add_widget(Label(text=record[1], size_hint_x=0.15))  # Emp ID
                box.add_widget(Label(text=record[2], size_hint_x=0.2))   # Name
                box.add_widget(Label(text=record[3], size_hint_x=0.25))  # Mill
                box.add_widget(Label(text=record[4], size_hint_x=0.25))  # Project

                # ATTENTION: Handle None values for check-in and check-out times
                checkin_time = record[5] if record[5] else "N/A"
                checkout_time = record[6] if record[6] else "N/A"

                box.add_widget(Label(text=checkin_time, size_hint_x=0.25))
                box.add_widget(Label(text=checkout_time, size_hint_x=0.25))
                
                self.ids.attendance_list.add_widget(box)
                
    def load_allowances(self):
        self.ids.allowance_list.clear_widgets()
        allowances = admin_db.get_all_allowances()
        self._display_allowances(allowances)

    def filter_allowances(self):
        emp_id = self.ids.filter_allowance_empid.text
        name = self.ids.filter_allowance_name.text
        allowances = admin_db.filter_allowances(emp_id, name)
        self.ids.allowance_list.clear_widgets()
        self._display_allowances(allowances)
        
    def _display_allowances(self, allowances):
        # Table Header
        header = BoxLayout(size_hint_y=None, height=dp(40), spacing=dp(5), padding=dp(5), background_color=(0.1, 0.5, 0.8, 1))
        header.add_widget(Label(text="Emp ID", bold=True, size_hint_x=0.2))
        header.add_widget(Label(text="Name", bold=True, size_hint_x=0.2))
        header.add_widget(Label(text="Amount", bold=True, size_hint_x=0.2))
        header.add_widget(Label(text="Description", bold=True, size_hint_x=0.2))
        header.add_widget(Label(text="Actions", bold=True, size_hint_x=0.2))
        self.ids.allowance_list.add_widget(header)

        if not allowances:
            self.ids.allowance_list.add_widget(Label(text="No allowances found.", size_hint_y=None, height=dp(40)))
            return

        for allowance in allowances:
            box = BoxLayout(size_hint_y=None, height=dp(60), spacing=dp(5), padding=dp(5))
            
            # The correct tuple from get_all_allowances() is (id, date, emp_id, amount, description, attachment, status, user_name).
            user_name = allowance[7]
            
            # Displaying the correct data from the returned tuple
            # The emp_id is now at index 2
            box.add_widget(Label(text=allowance[2], size_hint_x=0.2))    # emp_id
            box.add_widget(Label(text=user_name, size_hint_x=0.2))      # user_name
            # The amount is now at index 3
            box.add_widget(Label(text=f"{allowance[3]:.2f}", size_hint_x=0.2)) # amount
            # The description is now at index 4
            box.add_widget(Label(text=allowance[4], size_hint_x=0.2))    # description

            buttons_box = BoxLayout(size_hint_x=0.2, spacing=dp(5))
            delete_btn = Button(text="Delete", on_release=lambda x, aid=allowance[0]: self.delete_allowance_popup(aid))
            buttons_box.add_widget(delete_btn)
            box.add_widget(buttons_box)
            
            self.ids.allowance_list.add_widget(box)

    def delete_allowance_popup(self, allowance_id):
        def do_delete(instance):
            admin_db.delete_allowance(allowance_id)
            self.load_allowances()
            utils.popup_message("Success", "Allowance deleted.")
            popup.dismiss()
            
        content = BoxLayout(orientation='vertical', padding=dp(10), spacing=dp(10))
        content.add_widget(Label(text=f"Are you sure you want to delete allowance {allowance_id}?"))
        buttons = BoxLayout(size_hint_y=None, height=dp(40), spacing=dp(10))
        buttons.add_widget(Button(text="Yes", on_release=do_delete))
        buttons.add_widget(Button(text="No", on_release=lambda x: popup.dismiss()))
        content.add_widget(buttons)

        popup = Popup(title="Confirm Delete", content=content, size_hint=(0.7, 0.4))
        popup.open()

    def show_requests_popup(self):
        content = BoxLayout(orientation='vertical', padding=dp(10), spacing=dp(10))
        content.add_widget(Label(text="Pending Requests", font_size='20sp', size_hint_y=None, height=dp(40)))

        requests = admin_db.get_pending_allowance_requests()
        if not requests:
            content.add_widget(Label(text="No pending requests."))
        else:
            scroll_view = ScrollView(size_hint=(1,1))
            request_grid = GridLayout(cols=1, size_hint_y=None, spacing=dp(5))
            request_grid.bind(minimum_height=request_grid.setter('height'))

            for req in requests:
                box = BoxLayout(size_hint_y=None, height=dp(60), spacing=dp(5), padding=dp(5))
                box.add_widget(Label(text=f"Emp: {req[1]}\nAmount: {req[2]}\nDesc: {req[4]}", text_size=(Window.width * 0.5, None)))
                
                buttons_box = BoxLayout(size_hint_x=0.5, spacing=dp(5))
                approve_btn = Button(text="Approve", on_release=lambda x, rid=req[0]: self.approve_request(rid, popup))
                decline_btn = Button(text="Decline", on_release=lambda x, rid=req[0]: self.decline_request(rid, popup))
                buttons_box.add_widget(approve_btn)
                buttons_box.add_widget(decline_btn)
                
                box.add_widget(buttons_box)
                request_grid.add_widget(box)
                
            scroll_view.add_widget(request_grid)
            content.add_widget(scroll_view)

        close_btn = Button(text="Close", size_hint_y=None, height=dp(40), on_release=lambda x: popup.dismiss())
        content.add_widget(close_btn)
        
        popup = Popup(title="Requests", content=content, size_hint=(0.9, 0.9))
        popup.open()
        
    def approve_request(self, request_id, popup):
        # Get the employee ID directly from the allowance table
        emp_id = admin_db.get_emp_id_by_allowance_id(request_id)

        if emp_id:
            # Approve the request in the database
            admin_db.update_allowance_status(request_id, 'approved')
            
            # Send a message to the user
            message = "Your allowance request has been approved."
            admin_db.send_message_to_user(emp_id, message)
            
            utils.popup_message("Success", f"Request {request_id} approved. A message has been sent to the user.")
        else:
            utils.popup_message("Error", "Could not find the employee for this request.")

        popup.dismiss()
        self.show_requests_popup()

    def decline_request(self, request_id, popup):
        # Get the employee ID directly from the allowance table
        emp_id = admin_db.get_emp_id_by_allowance_id(request_id)
        
        if emp_id:
            # Decline the request in the database
            admin_db.update_allowance_status(request_id, 'declined')
            
            # Send a message to the user
            message = "Your allowance request has been declined."
            admin_db.send_message_to_user(emp_id, message)
            
            utils.popup_message("Success", f"Request {request_id} declined. A message has been sent to the user.")
        else:
            utils.popup_message("Error", "Could not find the employee for this request.")
            
        popup.dismiss()
        self.show_requests_popup()
        
    def load_messages(self):
        self.ids.message_list.clear_widgets()
        # This is correct for the admin
        messages = admin_db.get_all_messages()
        
        # Header
        header = BoxLayout(size_hint_y=None, height=dp(40), spacing=dp(5), padding=dp(5), background_color=(0.1, 0.5, 0.8, 1))
        header.add_widget(Label(text="Sender", bold=True, size_hint_x=0.2))
        header.add_widget(Label(text="Message", bold=True, size_hint_x=0.6))
        header.add_widget(Label(text="Date", bold=True, size_hint_x=0.2))
        self.ids.message_list.add_widget(header)

        if not messages:
            self.ids.message_list.add_widget(Label(text="No messages found.", size_hint_y=None, height=dp(40)))
            return

        for msg in messages:
            box = BoxLayout(size_hint_y=None, height=dp(60), spacing=dp(5), padding=dp(5))
            
            # msg[1] is 'emp_id' (Sender)
            # msg[2] is 'content' (Message)
            # msg[3] is 'created_at' (Date)
            sender_text = str(msg[1]) if msg[1] is not None else ""
            content_text = str(msg[2]) if msg[2] is not None else ""
            date_text = str(msg[3]) if msg[3] is not None else ""
            
            box.add_widget(Label(text=sender_text, text_size=(box.width*0.2, None), size_hint_x=0.2))
            box.add_widget(Label(text=content_text, text_size=(box.width*0.6, None), size_hint_x=0.6))
            box.add_widget(Label(text=date_text, text_size=(box.width*0.2, None), size_hint_x=0.2))
            self.ids.message_list.add_widget(box)

    def send_message(self):
        content = self.ids.msg_input.text
        if not content:
            utils.popup_message("Error", "Message cannot be empty.")
            return
        
        # This is the corrected line: call the broadcast function
        admin_db.send_message_to_all_users(content)
        
        self.ids.msg_input.text = ""
        self.load_messages()
        utils.popup_message("Success", "Message sent to all users.")

    def load_mills(self):
        self.ids.mill_list.clear_widgets()
        mills = admin_db.get_all_mills()
        # Table Header
        header = BoxLayout(size_hint_y=None, height=dp(40), spacing=dp(5), padding=dp(5), background_color=(0.1, 0.5, 0.8, 1))
        header.add_widget(Label(text="Name", bold=True, size_hint_x=0.3))
        header.add_widget(Label(text="Address", bold=True, size_hint_x=0.5))
        header.add_widget(Label(text="Actions", bold=True, size_hint_x=0.2))
        self.ids.mill_list.add_widget(header)

        if not mills:
            self.ids.mill_list.add_widget(Label(text="No mills found.", size_hint_y=None, height=dp(40)))
            return

        for mill in mills:
            box = BoxLayout(size_hint_y=None, height=dp(60), spacing=dp(5), padding=dp(5))
            box.add_widget(Label(text=mill[1], text_size=(box.width*0.3, None), size_hint_x=0.3))
            box.add_widget(Label(text=mill[2], text_size=(box.width*0.5, None), size_hint_x=0.5))
            
            buttons_box = BoxLayout(size_hint_x=0.2, spacing=dp(5))
            edit_btn = Button(text="Edit", on_release=lambda x, mid=mill[0]: self.edit_mill_popup(mid))
            delete_btn = Button(text="Delete", on_release=lambda x, mid=mill[0]: self.delete_mill_popup(mid))
            buttons_box.add_widget(edit_btn)
            buttons_box.add_widget(delete_btn)
            box.add_widget(buttons_box)
            self.ids.mill_list.add_widget(box)

    def add_mill(self):
        name = self.ids.mill_name_input.text
        address = self.ids.mill_address_input.text
        if not name or not address:
            utils.popup_message("Error", "Mill name and address are required.")
            return
        
        admin_db.add_mill(name, address)
        self.ids.mill_name_input.text = ""
        self.ids.mill_address_input.text = ""
        self.load_mills()
        utils.popup_message("Success", "Mill added successfully.")

    def edit_mill_popup(self, mill_id):
        mill = admin_db.get_mill(mill_id)
        if not mill: return

        content = BoxLayout(orientation='vertical', padding=dp(10), spacing=dp(10))
        name_input = TextInput(text=mill[1], hint_text="Mill Name", size_hint_y=None, height=dp(40))
        address_input = TextInput(text=mill[2], hint_text="Mill Address", size_hint_y=None, height=dp(40))
        content.add_widget(name_input)
        content.add_widget(address_input)
        
        def save_changes(instance):
            new_name = name_input.text
            new_address = address_input.text
            if new_name and new_address:
                admin_db.update_mill(mill_id, new_name, new_address)
                utils.popup_message("Success", "Mill updated successfully.")
                self.load_mills()
                popup.dismiss()
            else:
                utils.popup_message("Error", "All fields are required.")

        buttons = BoxLayout(size_hint_y=None, height=dp(40), spacing=dp(10))
        buttons.add_widget(Button(text="Save", on_release=save_changes))
        buttons.add_widget(Button(text="Cancel", on_release=lambda x: popup.dismiss()))
        content.add_widget(buttons)
        
        popup = Popup(title=f"Edit Mill {mill_id}", content=content, size_hint=(0.8, 0.6))
        popup.open()

    def delete_mill_popup(self, mill_id):
        def do_delete(instance):
            admin_db.delete_mill(mill_id)
            self.load_mills()
            utils.popup_message("Success", "Mill deleted.")
            popup.dismiss()
        
        content = BoxLayout(orientation='vertical', padding=dp(10), spacing=dp(10))
        content.add_widget(Label(text=f"Are you sure you want to delete mill {mill_id}?"))
        buttons = BoxLayout(size_hint_y=None, height=dp(40), spacing=dp(10))
        buttons.add_widget(Button(text="Yes", on_release=do_delete))
        buttons.add_widget(Button(text="No", on_release=lambda x: popup.dismiss()))
        content.add_widget(buttons)
        popup = Popup(title="Confirm Delete", content=content, size_hint=(0.7, 0.4))
        popup.open()

    def load_projects(self):
        self.ids.project_list.clear_widgets()
        projects = admin_db.get_all_projects()
        # Table Header
        header = BoxLayout(size_hint_y=None, height=dp(40), spacing=dp(5), padding=dp(5), background_color=(0.1, 0.5, 0.8, 1))
        header.add_widget(Label(text="Name", bold=True, size_hint_x=0.25))
        header.add_widget(Label(text="Description", bold=True, size_hint_x=0.5))
        header.add_widget(Label(text="Actions", bold=True, size_hint_x=0.25))
        self.ids.project_list.add_widget(header)

        if not projects:
            self.ids.project_list.add_widget(Label(text="No projects found.", size_hint_y=None, height=dp(40)))
            return
        
        for project in projects:
            box = BoxLayout(size_hint_y=None, height=dp(60), spacing=dp(5), padding=dp(5))
            box.add_widget(Label(text=project[1], text_size=(box.width*0.25, None), size_hint_x=0.25))
            box.add_widget(Label(text=project[2], text_size=(box.width*0.5, None), size_hint_x=0.5))
            
            buttons_box = BoxLayout(size_hint_x=0.25, spacing=dp(5))
            edit_btn = Button(text="Edit", on_release=lambda x, pid=project[0]: self.edit_project_popup(pid))
            delete_btn = Button(text="Delete", on_release=lambda x, pid=project[0]: self.delete_project_popup(pid))
            buttons_box.add_widget(edit_btn)
            buttons_box.add_widget(delete_btn)
            box.add_widget(buttons_box)
            self.ids.project_list.add_widget(box)

    def add_project(self):
        name = self.ids.project_name_input.text
        description = self.ids.project_description_input.text
        if not name or not description:
            utils.popup_message("Error", "Project name and description are required.")
            return
        
        admin_db.add_project(name, description)
        self.ids.project_name_input.text = ""
        self.ids.project_description_input.text = ""
        self.load_projects()
        utils.popup_message("Success", "Project added successfully.")

    def edit_project_popup(self, project_id):
        project = admin_db.get_project(project_id)
        if not project: return

        content = BoxLayout(orientation='vertical', padding=dp(10), spacing=dp(10))
        name_input = TextInput(text=project[1], hint_text="Project Name", size_hint_y=None, height=dp(40))
        description_input = TextInput(text=project[2], hint_text="Project Description", size_hint_y=None, height=dp(40))
        content.add_widget(name_input)
        content.add_widget(description_input)

        def save_changes(instance):
            new_name = name_input.text
            new_description = description_input.text
            if new_name and new_description:
                admin_db.update_project(project_id, new_name, new_description)
                utils.popup_message("Success", "Project updated successfully.")
                self.load_projects()
                popup.dismiss()
            else:
                utils.popup_message("Error", "All fields are required.")

        buttons = BoxLayout(size_hint_y=None, height=dp(40), spacing=dp(10))
        buttons.add_widget(Button(text="Save", on_release=save_changes))
        buttons.add_widget(Button(text="Cancel", on_release=lambda x: popup.dismiss()))
        content.add_widget(buttons)
        
        popup = Popup(title=f"Edit Project {project_id}", content=content, size_hint=(0.8, 0.6))
        popup.open()

    def delete_project_popup(self, project_id):
        def do_delete(instance):
            admin_db.delete_project(project_id)
            self.load_projects()
            utils.popup_message("Success", "Project deleted.")
            popup.dismiss()
        
        content = BoxLayout(orientation='vertical', padding=dp(10), spacing=dp(10))
        content.add_widget(Label(text=f"Are you sure you want to delete project {project_id}?"))
        buttons = BoxLayout(size_hint_y=None, height=dp(40), spacing=dp(10))
        buttons.add_widget(Button(text="Yes", on_release=do_delete))
        buttons.add_widget(Button(text="No", on_release=lambda x: popup.dismiss()))
        content.add_widget(buttons)
        popup = Popup(title="Confirm Delete", content=content, size_hint=(0.7, 0.4))
        popup.open()
    
    def reset_user_checkin(self):
        emp_id = self.ids.reset_emp_id_input.text.strip()
        date_str = self.ids.reset_date_input.text.strip()

        if not emp_id or not date_str:
            self.ids.reset_status.text = "Please enter both User ID/Name and Date."
            return

        try:
            # Validate date format
            datetime.strptime(date_str, '%Y-%m-%d')
        except ValueError:
            self.ids.reset_status.text = "Invalid date format. Use YYYY-MM-DD."
            return

        # Check if emp_id exists in the users table first
        conn = admin_db.connect()
        cursor = conn.cursor()
        cursor.execute("SELECT emp_id FROM users WHERE emp_id = ? OR name = ?", (emp_id, emp_id))
        user_record = cursor.fetchone()
        conn.close()

        if not user_record:
            self.ids.reset_status.text = "User not found."
            return

        # Get the actual emp_id from the database
        actual_emp_id = user_record[0]

        # Call the reset function
        rows_updated = admin_db.reset_checkin(actual_emp_id, date_str)

        if rows_updated > 0:
            self.ids.reset_status.text = f"Successfully reset check-in for {emp_id} on {date_str}."
        else:
            self.ids.reset_status.text = "No matching check-in record found to reset."


class AdminApp(App):
    def build(self):
        return Builder.load_file("admin_ui.kv")

if __name__ == "__main__":
    AdminApp().run()