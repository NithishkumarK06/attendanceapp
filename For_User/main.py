# main.py
import os
import random
import user_db
from datetime import datetime, timedelta
from kivy.app import App
from kivy.clock import Clock
from kivy.lang import Builder
from kivy.uix.screenmanager import Screen
from kivy.uix.popup import Popup
from kivy.uix.label import Label
from kivy.graphics.texture import Texture
from kivy.uix.textinput import TextInput

class DatePicker(TextInput):
    # You can add specific functionality here later
    pass


# optional libs
try:
    import cv2
except Exception:
    cv2 = None

try:
    import geocoder
    from geopy.distance import geodesic
except Exception:
    geocoder = None
    geodesic = None

# DB helpers
from user_db import (
    get_user_by_emp_or_name, update_user_password, get_mills,
    add_attendance_checkin, get_last_checkin_for_user, update_attendance_checkout,
    get_attendance_for_user, add_allowance_request, get_messages_for_user,get_projects
)

KV = "user_ui.kv"

# ---------- Utility ----------
def info_popup(title, text):
    p = Popup(title=title, content=Label(text=text), size_hint=(0.8, 0.6))
    p.open()

# ---------- Screen classes (they must be defined before loading .kv) ----------
class MainMenu(Screen):
    def on_pre_enter(self): pass
    def open_admin(self):
        info_popup("Admin", "Open admin app separately (this is user app).")

class UserLogin(Screen):
    def toggle_eye(self):
        pwd = self.ids.password
        pwd.password = not pwd.password
        self.ids.eye_btn.text = '👁' if pwd.password else '🚫'

    def do_login(self):
        ident = self.ids.ident.text.strip()
        pwd = self.ids.password.text.strip()
        if not ident or not pwd:
            self.ids.login_status.text = "Fill both fields"
            return
        row = get_user_by_emp_or_name(ident)
        if not row:
            self.ids.login_status.text = "User not found"
            return
        emp_id, name, db_pass, phone = row
        if pwd != db_pass:
            self.ids.login_status.text = "Invalid password"
            return
        app = App.get_running_app()
        app.current_user = emp_id
        app.current_name = name
        self.ids.ident.text = ''
        self.ids.password.text = ''
        self.ids.login_status.text = ''
        self.manager.current = 'dashboard'

    def open_messages(self):
        app = App.get_running_app()
        emp = app.current_user or self.ids.ident.text.strip()
        if not emp:
            info_popup("Messages", "Login first to view messages.")
            return
        msgs = user_db.get_messages_for_user(emp)
        self.check_for_new_messages()
        if not msgs:
            info_popup("Messages", "No messages.")
            return
        text = "\n\n".join([f"{m[1]}  —  {m[0]}" for m in msgs])
        info_popup("Messages", text)

class ForgotPassword(Screen):
    otp_value = None
    otp_for = None
    def send_otp(self):
        ident = self.ids.fp_ident.text.strip()
        if not ident:
            self.ids.fp_status.text = "Provide Emp ID or Name"
            return
        row = get_user_by_emp_or_name(ident)
        if not row:
            self.ids.fp_status.text = "User not found"
            return
        otp = str(random.randint(100000, 999999))
        self.otp_value = otp
        self.otp_for = ident
        # simulate sending to fixed admin number
        print(f"[SIMULATED OTP] Send to admin number (8675013445): {otp}")
        self.ids.fp_status.text = "OTP sent to admin (check terminal)"

class OTPVerify(Screen):
    def verify_otp(self):
        otp_entered = self.ids.otp_in.text.strip()
        forgot = self.manager.get_screen('forgot')
        if not forgot.otp_value:
            self.ids.otp_status.text = "Generate OTP first"
            return
        if otp_entered == forgot.otp_value:
            rs = self.manager.get_screen('reset')
            rs.ids.rp_ident.text = forgot.otp_for
            self.manager.current = 'reset'
        else:
            self.ids.otp_status.text = "Invalid OTP"

class ResetPassword(Screen):
    def update_password(self):
        ident = self.ids.rp_ident.text.strip()
        newp = self.ids.new_password.text.strip()
        if not ident or not newp:
            self.ids.reset_status.text = "All fields required"
            return
        rc = update_user_password(ident, newp)
        if rc:
            self.ids.reset_status.text = "Password updated. Login with new pass."
        else:
            self.ids.reset_status.text = "Failed to update"

class Dashboard(Screen):
    def open_profile(self):
        app = App.get_running_app()
        emp = app.current_user
        if not emp:
            info_popup("Profile", "Login first.")
            return
        row = get_user_by_emp_or_name(emp)
        if row:
            emp_id, name, pwd, phone = row
            ps = self.manager.get_screen('profile')
            ps.ids.p_emp.text = f"Emp ID: {emp_id}"
            ps.ids.p_name.text = f"Name: {name}"
            ps.ids.p_phone.text = f"Phone: {phone or ''}"
            self.manager.current = 'profile'
        else:
            info_popup("Profile", "User data not found.")
    
    def check_for_new_messages(self):
        # Get the current user from the main App object
        app = App.get_running_app()
        emp_data = app.current_user 

        if emp_data:
            emp_id = emp_data[0]
            
            unread_count = user_db.get_unread_message_count(emp_id)
            
            if unread_count > 0:
                self.ids.message_button.background_color = 1, 0, 0, 1 # Red for alert
                self.ids.message_button.text = f'Messages ({unread_count})'
            else:
                self.ids.message_button.background_color = 0.1, 0.5, 0.8, 1 # Revert to default
                self.ids.message_button.text = 'Messages'
                
            
    def open_messages(self):
        app = App.get_running_app()
        emp_id = app.current_user 

        if not emp_id:
            info_popup("Messages", "Login first.")
            return
        msgs = user_db.get_messages_for_user(emp_id)
 
        # mark as read before showing
        user_db.mark_all_messages_as_read(emp_id)
        self.check_for_new_messages()
    
        if not msgs:
            info_popup("Messages", "No messages.")
            return
    
        text = "\n\n".join([f"{m[1]} — {m[0]}" for m in msgs])  # content — date
        info_popup("Messages", text)

    def do_logout(self):
        app = App.get_running_app()
        app.current_user = None
        app.current_name = None
        self.manager.current = 'login'

class CheckInScreen(Screen):
    mill_names = []
    project_names=[]
    def on_pre_enter(self):
        mills = get_mills()
        self.mill_names = [m[0] for m in mills]
        try:
            self.ids.mill_spinner.values = self.mill_names
        except Exception:
            pass
        # Populate project spinner
        projects = get_projects()
        self.project_names = [p[1] for p in projects]  # Assuming project name is at index 1
        self.ids.project_spinner.values = self.project_names
        
        
        self.cam = None
        self.preview_running = False
        self.captured_path = None
        self.loc = None
        self.ids.loc_status.text = ""

    def on_mill_select(self, text):
        mills = get_mills()
        for m in mills:
            if m[0] == text:
                self.ids.mill_address.text = m[1] or ""
                return
        self.ids.mill_address.text = ""

    def get_location(self):
        if geocoder:
            g = geocoder.ip('me')
            if g.ok:
                lat, lon = g.latlng
                self.loc = (lat, lon)
                self.ids.loc_status.text = f"Got location: {lat:.5f}, {lon:.5f}"
                return
        self.ids.loc_status.text = "Failed to get location"

    def start_camera(self):
        if not cv2:
            info_popup("Camera", "OpenCV not installed — camera disabled.")
            return
        if self.preview_running:
            return
        self.cam = cv2.VideoCapture(0)
        self.preview_running = True
        Clock.schedule_interval(self.update_camera, 1.0 / 30)

    def update_camera(self, dt):
        if not self.preview_running or not self.cam:
            return
        ret, frame = self.cam.read()
        if not ret:
            return
        frame = cv2.flip(frame, 0)
        frame = cv2.flip(frame, 1)
        buf = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB).tobytes()
        tex = Texture.create(size=(frame.shape[1], frame.shape[0]), colorfmt='rgb')
        tex.blit_buffer(buf, colorfmt='rgb', bufferfmt='ubyte')
        self.ids.cam_preview.texture = tex

    def capture_photo(self):
        if not self.preview_running or not self.cam:
            info_popup("Capture", "Camera not running")
            return
        ret, frame = self.cam.read()
        if not ret:
            info_popup("Capture", "Failed to capture")
            return
        ts = datetime.now().strftime("%Y%m%d%H%M%S")
        fname = f"photo_{ts}.png"
        path = os.path.join(os.getcwd(), fname)
        cv2.imwrite(path, frame)
        self.captured_path = path
        info_popup("Captured", f"Saved to {path}")

    def stop_camera(self):
        if not self.preview_running:
            return
        self.preview_running = False
        if self.cam:
            self.cam.release()
            self.cam = None
        Clock.unschedule(self.update_camera)

    def do_checkin(self):
        now = datetime.now()
        cutoff = now.replace(hour=9, minute=30, second=0, microsecond=0)
        
        if now < cutoff:
            info_popup("Check In", "Check-in allowed only after 09:30 AM")
            return
            
        mill = self.ids.mill_spinner.text
        if not mill or mill == "Select Mill":
            info_popup("Check In", "Select a mill first")
            return
            
        project = self.ids.project_spinner.text
        if not project or project == "Select Project":
            info_popup("Check In", "Select a project first")
            return
            
        app = App.get_running_app()
        emp = app.current_user
        name = app.current_name
        date = now.date().strftime('%Y-%m-%d')
        checkin = now.strftime('%I:%M:%S %p')

        if not emp:
            info_popup("Check In", "Login first")
            return

        # Call the database function with the correct parameters
        att_id = add_attendance_checkin(emp, name, date, mill, project, checkin, self.captured_path)
        
        if att_id:
            app.last_checkin_id = att_id
            app.last_checkin_time = now
            info_popup("Checked In", f"Check-in recorded (id:{att_id})")
            self.manager.current = 'dashboard'
        else:
            info_popup("Error", "Check-in failed. Please try again.")


class CheckOutScreen(Screen):
    def on_pre_enter(self):
        app = App.get_running_app()
        emp = app.current_user
        self.ids.work_summary.text = ""
        self.ids.checkout_info.text = ""
        
        # This will return a tuple like (att_id, 'HH:MM:SS')
        lc = get_last_checkin_for_user(emp) if emp else None
        
        if lc:
            att_id, checkin_time_str = lc
            self.att_id = att_id
            
            try:
                # Corrected: Parse the time-only string and combine it with today's date
                checkin_time = datetime.strptime(checkin_time_str, "%I:%M:%S %p").time()
                self.checkin_datetime = datetime.combine(datetime.now().date(), checkin_time)
            except ValueError:
                # Fallback for older entries that might have a different format
                self.checkin_datetime = datetime.strptime(checkin_time_str, "%Y-%m-%d %H:%M:%S")

            now = datetime.now()
            
            self.ids.checkout_info.text = f"Last check-in: {checkin_time_str} (id:{att_id})"
            
            # Check if checkout date is after checkin date (this logic remains correct)
            if now.date() > self.checkin_datetime.date():
                self.ids.checkout_info.text += "\nEligible for checkout (overnight stay)."
            
            # Or if it's the same day and 8 hours have passed
            elif now >= self.checkin_datetime + timedelta(hours=8):
                self.ids.checkout_info.text += "\nEligible for checkout."
            
            # Otherwise, the user is not yet eligible
            else:
                remaining_time = (self.checkin_datetime + timedelta(hours=8)) - now
                mins = int(remaining_time.total_seconds() // 60)
                self.ids.checkout_info.text += f"\nNot yet eligible. Wait ~{mins} minutes."
        else:
            self.att_id = None
            self.checkin_datetime = None
            self.ids.checkout_info.text = "No previous check-in found."

class DetailsScreen(Screen):
    def on_pre_enter(self):
        self.load_details()

    def load_details(self):
        self.ids.details_box.clear_widgets()
        emp = App.get_running_app().current_user
        if not emp:
            info_popup("Details", "Login first.")
            return
        date = self.ids.filter_date.text.strip()
        mill = self.ids.filter_mill.text.strip()
        rows = get_attendance_for_user(emp, start_date=date or None, end_date=None, mill_name=mill or None)
        if not rows:
            self.ids.details_box.add_widget(Label(text="No records found"))
            return
        from kivy.metrics import dp
        for r in rows:
            att_id, mill_name, mill_address, checkin_time, checkout_time, photo = r
            txt = f"ID:{att_id}\nMill: {mill_name}\nAddress: {mill_address}\nIn: {checkin_time}\nOut: {checkout_time or '-'}"
            lbl = Label(text=txt, size_hint_y=None, height=dp(110))
            self.ids.details_box.add_widget(lbl)

class EmergencyScreen(Screen):
    def get_location(self):
        if geocoder:
            g = geocoder.ip('me')
            if g.ok:
                lat, lon = g.latlng
                self.loc = (lat, lon)
                info_popup("Location", f"{lat:.5f}, {lon:.5f}")
                return
        info_popup("Location", "Unable to get location")

    def do_emergency(self):
        mill = self.ids.em_mill.text.strip()
        if not mill:
            info_popup("Emergency", "Provide mill name")
            return
        emp = App.get_running_app().current_user
        if not emp:
            info_popup("Emergency", "Login first")
            return
        now = datetime.now()
        lat, lon = (None, None)
        if hasattr(self, 'loc') and self.loc:
            lat, lon = self.loc
        add_attendance_checkin(emp, mill, "", now.strftime("%Y-%m-%d %H:%M:%S"), lat, lon, None)
        info_popup("Emergency", "Emergency check-in saved")
        self.manager.current = 'dashboard'

class AllowanceScreen(Screen):
    def attach_file(self):
        info_popup("Attachment", "Attachment not implemented in demo.")

    def submit_request(self):
        amount_text = self.ids.req_amount.text.strip()
        req_date = self.ids.req_date.text.strip()
        desc = self.ids.req_desc.text.strip()
        emp = App.get_running_app().current_user

        if not desc or not req_date or not amount_text:
            info_popup("Allowance", "Please fill in all fields.")
            return
        try:
            amount = float(amount_text)
        except ValueError:
            info_popup("Allowance", "Amount must be a number.")
            return
            
        if not emp:
            info_popup("Allowance", "Login first.")
            return

        # Corrected call with 6 arguments in the right order
        user_db.add_allowance_request(emp, req_date, amount, desc, None, 'pending')

        info_popup("Allowance", "Request submitted to admin.")
        self.manager.current = 'dashboard'

class ProfileScreen(Screen):
    def update_password(self):
        emp = App.get_running_app().current_user
        newp = self.ids.p_new_pass.text.strip()
        if not emp or not newp:
            info_popup("Profile", "Login and enter new password.")
            return
        rc = update_user_password(emp, newp)
        if rc:
            info_popup("Profile", "Password updated.")
        else:
            info_popup("Profile", "Failed to update.")

# ---------- App ----------
class UserApp(App):
    current_user = None
    current_name = None
    last_checkin_id = None
    last_checkin_time = None

    def build(self):
        self.title = "User App"
        return Builder.load_file(KV)

if __name__ == "__main__":
    UserApp().run()
