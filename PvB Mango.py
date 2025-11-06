import time
import threading
import ctypes
import keyboard
import pygetwindow as gw
import customtkinter as ctk
import math
from PIL import Image, ImageDraw

print("Starting up PvB Mango...")

# Auto-resize Roblox window if it's open with error handling
try:
    roblox_windows = gw.getWindowsWithTitle("Roblox")
    if roblox_windows:
        roblox_window = roblox_windows[0]
        user32 = ctypes.windll.user32
        screen_width = user32.GetSystemMetrics(0)
        screen_height = user32.GetSystemMetrics(1)
        
        # Make Roblox window 55% of screen size
        new_width = int(screen_width * 0.55)
        new_height = int(screen_height * 0.7)
        
        try:
            roblox_window.resizeTo(new_width, new_height)
        except Exception as e:
            print(f"Note: Could not resize Roblox window: {e}")
        
        # Center the window with slight left offset
        x_position = (screen_width - new_width) // 2 - int(screen_width * 0.11)
        y_position = (screen_height - new_height) // 2
        
        try:
            roblox_window.moveTo(x_position, y_position)
        except Exception as e:
            print(f"Note: Could not move Roblox window: {e}")
        
        # Try to activate the window, but don't crash if it fails
        try:
            roblox_window.activate()
            print("Roblox window activated successfully")
        except Exception as e:
            print(f"Note: Could not activate Roblox window: {e}")
except Exception as e:
    print(f"Note: Roblox window not found or error during setup: {e}")

# Global color adjustment function
def adjust_brightness(hex_color, factor):
    """Adjust brightness of a hex color"""
    try:
        hex_color = hex_color.lstrip('#')
        if len(hex_color) == 3:
            hex_color = ''.join([c*2 for c in hex_color])
        r = int(hex_color[0:2], 16)
        g = int(hex_color[2:4], 16)
        b = int(hex_color[4:6], 16)
        r = min(255, int(r * factor))
        g = min(255, int(g * factor))
        b = min(255, int(b * factor))
        return f"#{r:02x}{g:02x}{b:02x}"
    except:
        return hex_color

# Global color application function
def apply_color_change(element, color):
    """Apply color changes globally across the GUI"""
    print(f"[DEBUG] Applying color '{color}' to '{element}'")
    try:
        if element == "Main Background":
            main_frame.configure(fg_color=color)
            tabview_container.configure(fg_color=color)
            for tab in [tab1, tab2, tab3, tab4, tab5, tab6, tab7, tab8]:
                for child in tab.winfo_children():
                    if isinstance(child, ctk.CTkFrame):
                        child.configure(fg_color=color)

        elif element == "Tab Background":
            tabview.configure(fg_color=color, segmented_button_fg_color=color)

        elif element == "Checkbox Color":
            all_cbs = tab1_checkboxes + tab2_checkboxes + tab3_checkboxes
            for cb in all_cbs:
                cb.configure(fg_color=color, hover_color=adjust_brightness(color, 1.2))

        elif element == "Text Color":
            tabview.configure(text_color=color)
            for cb in tab1_checkboxes + tab2_checkboxes + tab3_checkboxes:
                cb.configure(text_color=color)
            if ui_references.get('bottom_status_label'):
                ui_references['bottom_status_label'].configure(text_color=color)

        elif element == "Button Color":
            if 'buttons' in ui_references:
                for btn in ui_references['buttons']:
                    btn.configure(fg_color=color, hover_color=adjust_brightness(color, 1.2))

        elif element == "Border Color":
            if 'border_frames' in ui_references:
                for frame in ui_references['border_frames']:
                    frame.configure(border_color=color)

        elif element == "Status Background":
            # if you have a bottom status frame, you can color it here
            pass

        elif element == "Status Text":
            if ui_references.get('bottom_status_label'):
                ui_references['bottom_status_label'].configure(text_color=color)

        elif element == "Active Tab Color":
            tabview.configure(segmented_button_selected_color=color)

        elif element == "Scrollbar Color":
            pass  # optional future visual update

        elif element == "Accent Color":
            pass  # optional future visual update

        main.update()
        print(f"[SUCCESS] GUI updated for '{element}' → {color}")
    except Exception as e:
        print(f"[ERROR] Failed to apply color '{color}' to '{element}': {e}")

# Setup the main application window
ctk.set_appearance_mode("Dark")
ctk.set_default_color_theme("dark-blue")

main = ctk.CTk()
main.geometry("451x790+1265+140")
main.overrideredirect(True)
main.resizable(False, False)
main.attributes('-topmost', True)
main.configure(fg_color="#000000")
main.attributes('-transparentcolor', '#000000')
main.attributes('-toolwindow', True)

# Create main frame with rounded corners
main_frame = ctk.CTkFrame(main, corner_radius=25, fg_color="#2b2b2b")
main_frame.pack(fill="both", expand=True, padx=1, pady=1)

# Container for tabs
tabview_container = ctk.CTkFrame(main_frame, fg_color="#2b2b2b")
tabview_container.pack(fill="both", expand=True, padx=1, pady=(60, 15))

# Create the tab system with updated hover color
tabview = ctk.CTkTabview(
    tabview_container, 
    fg_color="#2b2b2b",
    segmented_button_fg_color="#2b2b2b",
    segmented_button_selected_color="#1a1a1a",
    segmented_button_selected_hover_color="#6b6b6b",
    text_color="#ffffff"
)
tabview.pack(fill="both", expand=True)

# Create all the tabs
tab1 = tabview.add("Seeds")
tab2 = tabview.add("Gears")
tab3 = tabview.add("Extras")
tab4 = tabview.add("Settings")
tab5 = tabview.add("Webhooks")
tab6 = tabview.add("Customize")
tab7 = tabview.add("Info")
tab8 = tabview.add("Donate")
tabview.set("Seeds")

# Store our checkboxes
tab1_checkboxes = []
tab2_checkboxes = []
tab3_checkboxes = []

# Store UI elements for color customization
ui_elements = {}
current_colors = {}

# Store references to important UI elements that need color updates
ui_references = {
    'main_frame': None,
    'tabview': None,
    'bottom_status_label': None
}

# Macro controller
class Macro:
    def __init__(self):
        self.running = False
        self.thread = None
        
    def toggle(self):
        if self.running:
            self.stop()
        else:
            self.start()
    
    def start(self):
        if not self.running:
            self.running = True
            self.thread = threading.Thread(target=self.run)
            self.thread.daemon = True
            self.thread.start()
            print("Macro started!")
            update_bottom_status("Running", True)
    
    def stop(self):
        if self.running:
            self.running = False
            if self.thread and self.thread.is_alive():
                self.thread.join(timeout=1.0)
            print("Macro stopped")
            update_bottom_status("Ready", False)
    
    def run(self):
        cycle = 0
        while self.running:
            cycle += 1
            print(f"Macro running - Cycle {cycle}")
            
            selected = []
            for cb in tab1_checkboxes:
                if hasattr(cb, 'get') and cb.get() == 1:
                    selected.append(cb.cget("text"))
            
            if selected:
                print(f"Planting: {', '.join(selected)}")
            
            if cycle % 5 == 0:
                update_bottom_status(f"Running... Cycle {cycle}", True)
            
            time.sleep(1)

macro = Macro()

# Create the same layout for all tabs
def create_tab_layout(tab, content_callback=None, show_buttons=False):
    content_frame = ctk.CTkFrame(tab, fg_color="#2b2b2b")
    content_frame.pack(fill="both", expand=True, padx=10, pady=10)
    
    if show_buttons:
        buttons_frame = ctk.CTkFrame(content_frame, fg_color="#2b2b2b")
        buttons_frame.pack(fill="x", padx=0, pady=(0, 10))
        
        select_all_btn = ctk.CTkButton(buttons_frame, text="Select All", width=100, height=30,
                     fg_color="#424242", hover_color="#525252", text_color="white",
                     command=lambda: [cb.select() for cb in tab1_checkboxes])
        select_all_btn.pack(side="left", padx=5)
        
        deselect_all_btn = ctk.CTkButton(buttons_frame, text="Deselect All", width=100, height=30,
                     fg_color="#424242", hover_color="#525252", text_color="white",
                     command=lambda: [cb.deselect() for cb in tab1_checkboxes])
        deselect_all_btn.pack(side="left", padx=5)
        
        # Store buttons for color updates
        if 'buttons' not in ui_references:
            ui_references['buttons'] = []
        ui_references['buttons'].extend([select_all_btn, deselect_all_btn])
    
    outline_frame = ctk.CTkFrame(content_frame, fg_color="#2b2b2b", border_color="white", border_width=1)
    outline_frame.pack(fill="both", expand=True, padx=0, pady=0)
    
    inner_frame = ctk.CTkFrame(outline_frame, fg_color="#2b2b2b")
    inner_frame.pack(fill="both", expand=True, padx=10, pady=10)
    
    if content_callback:
        content_callback(inner_frame)
    
    bottom_outline = ctk.CTkFrame(content_frame, fg_color="#2b2b2b", border_color="white", border_width=1, height=140)
    bottom_outline.pack(fill="x", padx=0, pady=(10, 0))
    bottom_outline.pack_propagate(False)
    
    # Store frames for border color updates
    if 'border_frames' not in ui_references:
        ui_references['border_frames'] = []
    ui_references['border_frames'].extend([outline_frame, bottom_outline])
    
    return outline_frame, bottom_outline

# Seeds tab content
def create_tab1_content(inner_frame):
    column1_seeds = [
        "Cactus Seed", "Strawberry Seed", "Pumpkin Seed", 
        "Sunflower Seed", "Dragon Fruit Seed", "Eggplant Seed",
        "Watermelon Seed", "Grape Seed"
    ]
    
    column2_seeds = [
        "Cocotank Seed", "Carninvorous Seed", "Mr carrot Seed",
        "Tomatrio Seed", "Shroombino Seed", "Mango Seed", 
        "King Limone Seed"
    ]
    
    columns_frame = ctk.CTkFrame(inner_frame, fg_color="#2b2b2b")
    columns_frame.pack(fill="both", expand=True)
    
    left_frame = ctk.CTkFrame(columns_frame, fg_color="#2b2b2b")
    left_frame.pack(side="left", fill="both", expand=True, padx=(0, 5))
    
    right_frame = ctk.CTkFrame(columns_frame, fg_color="#2b2b2b")
    right_frame.pack(side="right", fill="both", expand=True, padx=(5, 0))
    
    for seed in column1_seeds:
        cb = ctk.CTkCheckBox(left_frame, text=seed, fg_color="#424242", hover_color="#525252", text_color="white")
        cb.pack(pady=4, padx=8, anchor="w")
        tab1_checkboxes.append(cb)
    
    for seed in column2_seeds:
        cb = ctk.CTkCheckBox(right_frame, text=seed, fg_color="#424242", hover_color="#525252", text_color="white")
        cb.pack(pady=4, padx=8, anchor="w")
        tab1_checkboxes.append(cb)

# Gears tab content
def create_tab2_content(inner_frame):
    gears = [
        "Water Buucket", "Frost Grenade", "Banana Gun", 
        "Frost Blower", "Carrot Launcher"
    ]
    
    for gear in gears:
        cb = ctk.CTkCheckBox(inner_frame, text=gear, fg_color="#424242", hover_color="#525252", text_color="white")
        cb.pack(pady=6, padx=12, anchor="w")
        tab2_checkboxes.append(cb)

# Extras tab content
def create_tab3_content(inner_frame):
    extras = [
        "Story Mode", "Equip Best Brainrots & Collect Money"
    ]
    
    for extra in extras:
        cb = ctk.CTkCheckBox(inner_frame, text=extra, fg_color="#424242", hover_color="#525252", text_color="white")
        cb.pack(pady=6, padx=12, anchor="w")
        tab3_checkboxes.append(cb)

# Color Picker Class
class SimpleColorPicker(ctk.CTkToplevel):
    def __init__(self, parent, callback, current_color="#FFFFFF", default_color="#FFFFFF", element_name="UI Element"):
        super().__init__(parent)
        self.callback = callback
        self.original_color = current_color
        self.selected_color = current_color
        self.default_color = default_color
        self.element_name = element_name
        self.color_applied = False
        self.setup_window()
        self.create_widgets()
        self.bind_events()
        
        # Make it non-modal so user can interact with main GUI
        self.transient(parent)
        self.lift()
        self.focus_force()
        
        # Keep window on top but allow main GUI interaction
        self.attributes('-topmost', True)
        
        print(f"Color picker opened for {element_name} with current color {current_color}")
    
    def setup_window(self):
        """Setup window properties"""
        self.title("Color Picker")
        self.geometry("450x650")
        self.resizable(False, False)
        self.attributes('-topmost', True)
        self.configure(fg_color="#2b2b2b")  # Match the main GUI grey
        self.center_on_screen()
    
    def center_on_screen(self):
        """Position the color picker in the center of the screen"""
        screen_width = self.winfo_screenwidth()
        screen_height = self.winfo_screenheight()
        picker_width = 450
        picker_height = 650
        x = (screen_width - picker_width) // 2
        y = (screen_height - picker_height) // 2
        self.geometry(f"{picker_width}x{picker_height}+{x}+{y}")
    
    def create_widgets(self):
        """Create all UI widgets"""
        main_frame = ctk.CTkFrame(self, fg_color="#2b2b2b")
        main_frame.pack(pady=15, padx=15, fill="both", expand=True)
        
        self.create_element_display(main_frame)
        self.create_color_wheel(main_frame)
        self.create_color_displays(main_frame)
        self.create_hex_input(main_frame)
        self.create_control_buttons(main_frame)
    
    def create_element_display(self, parent):
        """Create element name display at the top"""
        element_frame = ctk.CTkFrame(parent, fg_color="transparent")
        element_frame.pack(pady=5)
        
        element_label = ctk.CTkLabel(
            element_frame, 
            text=f"Customizing: {self.element_name}", 
            font=("Arial", 14, "bold"),
            text_color="white"
        )
        element_label.pack()
    
    def create_color_wheel(self, parent):
        """Create the color wheel display"""
        wheel_frame = ctk.CTkFrame(parent, fg_color="transparent")
        wheel_frame.pack(pady=10)
        
        wheel_image = self.generate_color_wheel(300, 300)
        self.image_label = ctk.CTkLabel(wheel_frame, image=wheel_image, text="")
        self.image_label.pack()
        
        self.wheel_size = 300
        self.wheel_center = self.wheel_size // 2
        self.wheel_radius = self.wheel_size // 2 - 10
    
    def create_color_displays(self, parent):
        """Create current color and selected color displays"""
        colors_frame = ctk.CTkFrame(parent, fg_color="transparent")
        colors_frame.pack(pady=15, fill="x")
        
        left_frame = ctk.CTkFrame(colors_frame, fg_color="transparent")
        left_frame.pack(side="left", expand=True)
        
        right_frame = ctk.CTkFrame(colors_frame, fg_color="transparent")
        right_frame.pack(side="right", expand=True)
        
        ctk.CTkLabel(left_frame, text="Current Color", font=("Arial", 12, "bold"), text_color="white").pack(pady=(0, 5))
        self.current_color_display = ctk.CTkFrame(left_frame, width=80, height=80, corner_radius=10, 
                                              fg_color="#2b2b2b", border_width=3, border_color="white")
        self.current_color_display.pack(pady=5)
        self.current_color_display.pack_propagate(False)
        
        ctk.CTkLabel(right_frame, text="Selected Color", font=("Arial", 12, "bold"), text_color="white").pack(pady=(0, 5))
        self.selected_color_display = ctk.CTkFrame(right_frame, width=80, height=80, corner_radius=10, 
                                                 fg_color=self.selected_color, border_width=3, border_color="white")
        self.selected_color_display.pack(pady=5)
        self.selected_color_display.pack_propagate(False)
    
    def create_hex_input(self, parent):
        """Create hex code input area"""
        hex_frame = ctk.CTkFrame(parent, fg_color="transparent")
        hex_frame.pack(pady=15, fill="x")
        
        ctk.CTkLabel(hex_frame, text="Hex Color Code:", font=("Arial", 12, "bold"), text_color="white").pack(pady=(0, 8))
        
        input_frame = ctk.CTkFrame(hex_frame, fg_color="transparent")
        input_frame.pack(anchor="center")
        
        self.hex_entry = ctk.CTkEntry(input_frame, width=200, height=35, 
                                     font=("Arial", 12),
                                     placeholder_text="#FFFFFF",
                                     text_color="white")
        self.hex_entry.pack(side="left", padx=(0, 10))
        self.hex_entry.insert(0, self.selected_color)
        
        self.apply_hex_btn = ctk.CTkButton(input_frame, text="Apply Hex", 
                                          width=80, height=35,
                                          font=("Arial", 12),
                                          fg_color="#424242",
                                          hover_color="#525252",
                                          text_color="white",
                                          command=self.apply_hex_color)
        self.apply_hex_btn.pack(side="left")
    
    def create_control_buttons(self, parent):
        """Create control buttons"""
        btn_frame = ctk.CTkFrame(parent, fg_color="transparent")
        btn_frame.pack(pady=20)
        
        self.apply_btn = ctk.CTkButton(
            btn_frame, 
            text="Apply Color", 
            command=self.apply_color, 
            width=120, 
            height=40,
            fg_color="#424242",  # Changed to matching grey
            hover_color="#525252",
            text_color="white",
            font=("Arial", 14, "bold")
        )
        self.apply_btn.pack(pady=5)
        
        secondary_frame = ctk.CTkFrame(btn_frame, fg_color="transparent")
        secondary_frame.pack(pady=10)
        
        self.reset_btn = ctk.CTkButton(
            secondary_frame, 
            text="Reset to Default", 
            command=self.reset_to_default, 
            width=120, 
            height=35,
            fg_color="#424242",
            hover_color="#525252",
            text_color="white",
            font=("Arial", 12)
        )
        self.reset_btn.pack(side="left", padx=5)
        
        self.cancel_btn = ctk.CTkButton(
            secondary_frame, 
            text="Cancel", 
            command=self.cancel_picker, 
            width=120, 
            height=35,
            fg_color="#AA0000",
            hover_color="#CC0000",
            text_color="white",
            font=("Arial", 12)
        )
        self.cancel_btn.pack(side="left", padx=5)
    
    def bind_events(self):
        """Bind mouse and keyboard events"""
        self.image_label.bind("<Button-1>", self.on_mouse_click)
        self.image_label.bind("<Motion>", self.on_mouse_move)
        self.hex_entry.bind("<Return>", lambda e: self.apply_hex_color())
    
    def generate_color_wheel(self, width, height):
        """Generate the color wheel image with white outline"""
        # Create image with transparent background
        image = Image.new("RGBA", (width, height), (0, 0, 0, 0))
        draw = ImageDraw.Draw(image)
        
        center_x, center_y = width // 2, height // 2
        radius = min(width, height) // 2 - 10
        
        # Draw the color wheel
        for y in range(height):
            for x in range(width):
                dx = x - center_x
                dy = y - center_y
                distance = math.sqrt(dx*dx + dy*dy)
                
                if distance <= radius:
                    angle = math.degrees(math.atan2(dy, dx)) % 360
                    color = self.calculate_color(angle, distance, radius)
                    draw.point((x, y), fill=color)
        
        # Add white outline around the circle
        outline_bbox = [
            center_x - radius, 
            center_y - radius, 
            center_x + radius, 
            center_y + radius
        ]
        draw.ellipse(outline_bbox, outline="white", width=2)
        
        return ctk.CTkImage(light_image=image, dark_image=image, size=(width, height))
    
    def calculate_color(self, angle, distance, radius):
        """Calculate color from position"""
        hue = angle / 360.0
        saturation = distance / radius
        rgb = self.hsv_to_rgb(hue, saturation, 1.0)
        return tuple(int(c * 255) for c in rgb)
    
    def get_color_at_position(self, x, y):
        """Get color at mouse position"""
        dx = x - self.wheel_center
        dy = y - self.wheel_center
        distance = math.sqrt(dx*dx + dy*dy)
        
        if distance > self.wheel_radius:
            return None
        
        angle = math.degrees(math.atan2(dy, dx)) % 360
        hue = angle / 360.0
        saturation = distance / self.wheel_radius
        
        rgb = self.hsv_to_rgb(hue, saturation, 1.0)
        return self.rgb_to_hex(rgb)
    
    def on_mouse_move(self, event):
        """Handle mouse movement - update current color"""
        color = self.get_color_at_position(event.x, event.y)
        if color:
            self.current_color_display.configure(fg_color=color)
        else:
            self.current_color_display.configure(fg_color="#2b2b2b")
    
    def on_mouse_click(self, event):
        """Handle left mouse click - select color"""
        color = self.get_color_at_position(event.x, event.y)
        if color:
            self.set_selected_color(color)
            print(f"Selected color from wheel: {color}")
    
    def set_selected_color(self, color):
        """Set the selected color and update display"""
        self.selected_color = color
        self.selected_color_display.configure(fg_color=color)
        self.hex_entry.delete(0, "end")
        self.hex_entry.insert(0, color)
        print(f"Selected color updated to: {color}")
    
    def apply_hex_color(self):
        """Apply hex color from input"""
        hex_code = self.hex_entry.get().strip()
        
        if self.is_valid_hex(hex_code):
            if not hex_code.startswith('#'):
                hex_code = '#' + hex_code
            
            if len(hex_code) == 4:
                hex_code = f"#{hex_code[1]}{hex_code[1]}{hex_code[2]}{hex_code[2]}{hex_code[3]}{hex_code[3]}"
            
            hex_code = hex_code.upper()
            self.set_selected_color(hex_code)
            print(f"Applied hex color: {hex_code}")
        else:
            self.show_input_error()
    
    def is_valid_hex(self, hex_code):
        """Check if hex code is valid"""
        hex_code = hex_code.lstrip('#')
        return len(hex_code) in [3, 6] and all(c in '0123456789ABCDEFabcdef' for c in hex_code)
    
    def show_input_error(self):
        """Show input error visually"""
        original_border = self.hex_entry.cget("border_color")
        self.hex_entry.configure(border_color="red")
        self.after(1000, lambda: self.hex_entry.configure(border_color=original_border))
    
    def apply_color(self):
        """Apply the selected color and keep window open"""
        print(f"\n{'='*50}")
        print(f"APPLYING COLOR: {self.selected_color}")
        print(f"TO ELEMENT: {self.element_name}")
        print(f"{'='*50}\n")
        
        # Call the callback to update the UI immediately
        try:
            print(f"Calling callback function...")
            self.callback(self.selected_color)
            print(f"✓ Callback executed successfully")
            
            # Flash the apply button to show it worked (using matching grey colors)
            original_color = self.apply_btn.cget("fg_color")
            original_hover = self.apply_btn.cget("hover_color")
            self.apply_btn.configure(fg_color="#525252", hover_color="#626262", text="✓ Applied!")
            self.after(800, lambda: self.apply_btn.configure(
                fg_color=original_color, 
                hover_color=original_hover,
                text="Apply Color"
            ))
            
        except Exception as e:
            print(f"✗ ERROR in callback: {e}")
            import traceback
            traceback.print_exc()
            
            # Show error feedback
            self.apply_btn.configure(fg_color="#AA0000", text="✗ Error!")
            self.after(1000, lambda: self.apply_btn.configure(
                fg_color="#424242", 
                text="Apply Color"
            ))
    
    def reset_to_default(self):
        """Reset to default color"""
        self.set_selected_color(self.default_color)
        print(f"Reset to default color: {self.default_color}")
    
    def cancel_picker(self):
        """Cancel without applying any changes"""
        print("Color picker cancelled - no changes applied")
        self.destroy()
    
    def hsv_to_rgb(self, h, s, v):
        """Convert HSV to RGB"""
        if s == 0.0:
            return (v, v, v)
        
        i = int(h * 6.0)
        f = (h * 6.0) - i
        p = v * (1.0 - s)
        q = v * (1.0 - s * f)
        t = v * (1.0 - s * (1.0 - f))
        
        i = i % 6
        
        if i == 0: return (v, t, p)
        elif i == 1: return (q, v, p)
        elif i == 2: return (p, v, t)
        elif i == 3: return (p, q, v)
        elif i == 4: return (t, p, v)
        else: return (v, p, q)
    
    def rgb_to_hex(self, rgb):
        """Convert RGB to hex"""
        r, g, b = [int(x * 255) for x in rgb]
        return f"#{r:02x}{g:02x}{b:02x}".upper()

# Customize tab content
def create_tab6_content(inner_frame):
    default_colors = {
        "Main Background": "#2b2b2b",
        "Tab Background": "#2b2b2b",
        "Checkbox Color": "#424242",
        "Text Color": "#ffffff",
        "Button Color": "#424242",
        "Border Color": "#ffffff",
        "Status Background": "#2b2b2b",
        "Status Text": "#ffffff",
        "Active Tab Color": "#1a1a1a",
        "Scrollbar Color": "#424242",
        "Accent Color": "#007bff"
    }
    
    for color_key, color_value in default_colors.items():
        current_colors[color_key] = color_value
    
    def create_color_selector(parent, label, color_key):
        """Create a color selector row"""
        row_frame = ctk.CTkFrame(parent, fg_color="#2b2b2b")
        row_frame.pack(fill="x", pady=5)
        
        ctk.CTkLabel(row_frame, text=label, text_color="white", width=150).pack(side="left", padx=5)
        
        color_preview = ctk.CTkFrame(row_frame, width=30, height=30, fg_color=current_colors[color_key], 
                                    corner_radius=5, border_width=2, border_color="white")
        color_preview.pack(side="left", padx=5)
        
        color_value = ctk.CTkLabel(row_frame, text=current_colors[color_key], text_color="white", width=80)
        color_value.pack(side="left", padx=5)
        
        def change_color_callback(new_color):
            try:
                print(f"[DEBUG] Color callback triggered for '{color_key}' → {new_color}")

                # Save the color globally
                current_colors[color_key] = new_color

                # Update local preview
                color_preview.configure(fg_color=new_color)

                # Update value label
                color_value.configure(text=new_color)

                # Ensure we're calling the *real* global apply function from the main root
                global apply_color_change
                if callable(apply_color_change):
                    apply_color_change(color_key, new_color)
                else:
                    print("[ERROR] Global apply_color_change not found or not callable")

                # Force a full UI refresh on the main window
                main.update_idletasks()
                main.update()

                print(f"[SUCCESS] '{color_key}' successfully updated to {new_color}")

            except Exception as e:
                print(f"[ERROR] change_color_callback failed for '{color_key}': {e}")
        
        def open_color_picker():
            print(f"Opening color picker for {color_key}")
            # Pass main as the master to ensure proper callback communication
            picker = SimpleColorPicker(
                master=main,  # Critical fix: pass main as master
                callback=change_color_callback, 
                current_color=current_colors[color_key],
                default_color=default_colors[color_key],
                element_name=label
            )
        
        change_btn = ctk.CTkButton(
            row_frame, 
            text="Change", 
            width=80, 
            fg_color="#424242",
            hover_color="#525252",
            text_color="white",
            command=open_color_picker
        )
        change_btn.pack(side="left", padx=5)
        
        def reset_to_default():
            change_color_callback(default_colors[color_key])
        
        reset_btn = ctk.CTkButton(
            row_frame, 
            text="Reset", 
            width=60, 
            fg_color="#424242",
            hover_color="#525252",
            text_color="white",
            command=reset_to_default
        )
        reset_btn.pack(side="left", padx=5)
        
        ui_elements[color_key] = {
            'preview': color_preview,
            'value_label': color_value
        }
        
        return color_preview, color_value, change_btn, reset_btn
    
    scroll_frame = ctk.CTkScrollableFrame(inner_frame, fg_color="#2b2b2b", height=350)
    scroll_frame.pack(fill="both", expand=True, pady=10)
    
    create_color_selector(scroll_frame, "Main Background", "Main Background")
    create_color_selector(scroll_frame, "Tab Background", "Tab Background")
    create_color_selector(scroll_frame, "Active Tab Color", "Active Tab Color")
    create_color_selector(scroll_frame, "Checkbox Color", "Checkbox Color")
    create_color_selector(scroll_frame, "Text Color", "Text Color")
    create_color_selector(scroll_frame, "Button Color", "Button Color")
    create_color_selector(scroll_frame, "Border Color", "Border Color")
    create_color_selector(scroll_frame, "Status Background", "Status Background")
    create_color_selector(scroll_frame, "Status Text", "Status Text")
    create_color_selector(scroll_frame, "Scrollbar Color", "Scrollbar Color")
    create_color_selector(scroll_frame, "Accent Color", "Accent Color")
    
    def apply_all_changes():
        """Force apply all current colors"""
        print("\n=== APPLYING ALL COLORS ===")
        for color_key, color_value in current_colors.items():
            print(f"Applying {color_key}: {color_value}")
            apply_color_change(color_key, color_value)
        print("=== ALL COLORS APPLIED ===\n")
        
        # Show success feedback with matching grey
        apply_all_btn.configure(fg_color="#525252", text="✓ Applied!")
        main.after(1500, lambda: apply_all_btn.configure(
            fg_color="#424242", 
            text="Apply All Changes"
        ))
    
    apply_all_btn = ctk.CTkButton(
        inner_frame,
        text="Apply All Changes",
        fg_color="#424242",  # Changed to matching grey
        hover_color="#525252",
        text_color="white",
        command=apply_all_changes,
        height=40,
        font=("Arial", 14, "bold")
    )
    apply_all_btn.pack(pady=5)
    
    # Store this button for color updates
    if 'buttons' not in ui_references:
        ui_references['buttons'] = []
    ui_references['buttons'].append(apply_all_btn)
    
    def reset_all_colors():
        """Reset all colors to default"""
        print("\n=== RESETTING ALL COLORS ===")
        for color_key in default_colors:
            current_colors[color_key] = default_colors[color_key]
            apply_color_change(color_key, default_colors[color_key])
            
            # Update the UI elements in the customize tab
            if color_key in ui_elements:
                ui_elements[color_key]['preview'].configure(fg_color=default_colors[color_key])
                ui_elements[color_key]['value_label'].configure(text=default_colors[color_key])
        
        print("=== ALL COLORS RESET ===\n")
        main.update()
    
    reset_all_btn = ctk.CTkButton(
        inner_frame,
        text="Reset All Colors to Default",
        fg_color="#424242",
        hover_color="#525252",
        text_color="white",
        command=reset_all_colors,
        height=40
    )
    reset_all_btn.pack(pady=5)
    
    # Store this button for color updates
    ui_references['buttons'].append(reset_all_btn)

# Create tab layouts and store references
ui_references['main_frame'] = main_frame
ui_references['tabview'] = tabview

create_tab_layout(tab1, create_tab1_content, show_buttons=True)
create_tab_layout(tab2, create_tab2_content)
create_tab_layout(tab3, create_tab3_content)
create_tab_layout(tab4)
create_tab_layout(tab5)
create_tab_layout(tab6, create_tab6_content)
create_tab_layout(tab7)
create_tab_layout(tab8)

def create_rounded_window(width, height, x, y, text=None):
    window = ctk.CTkToplevel(main)
    window.geometry(f"{width}x{height}+{x}+{y}")
    window.overrideredirect(True)
    window.resizable(False, False)
    window.attributes('-topmost', False)
    window.configure(fg_color="#000000")
    window.attributes('-transparentcolor', '#000000')
    window.attributes('-toolwindow', True)

    frame = ctk.CTkFrame(window, corner_radius=25, fg_color="#2b2b2b")
    frame.pack(fill="both", expand=True, padx=1, pady=1)
    
    if text:
        status_label = ctk.CTkLabel(
            frame,
            text=text,
            font=("Arial", 23, "bold"),
            text_color="white"
        )
        status_label.pack(expand=True)
    
    window.lower(main)
    return window

def create_bottom_window():
    window = ctk.CTkToplevel(main)
    window.geometry("1155x55+190+876")
    window.overrideredirect(True)
    window.resizable(False, False)
    window.attributes('-topmost', False)
    window.configure(fg_color="#000000")
    window.attributes('-transparentcolor', '#000000')
    window.attributes('-toolwindow', True)

    frame = ctk.CTkFrame(window, corner_radius=25, fg_color="#2b2b2b")
    frame.pack(fill="both", expand=True, padx=1, pady=1)
    
    global bottom_status_label
    bottom_status_label = ctk.CTkLabel(
        frame,
        text="PvB Mango | Status: Ready | Press F2 to start | H to hide UI",
        font=("Arial", 20, "bold"),
        text_color="white"
    )
    bottom_status_label.pack(expand=True)
    
    # Store reference for color updates
    ui_references['bottom_status_label'] = bottom_status_label
    
    window.lower(main)
    return window

def update_bottom_status(status, is_running):
    if is_running:
        text = f"PvB Mango | Status: Running | Press F2 to stop | H to hide UI"
        color = "#00FF00"
    else:
        text = f"PvB Mango | Status: Ready | Press F2 to start | H to hide UI"
        color = "#FFFFFF"
    
    bottom_status_label.configure(text=text, text_color=color)

top = create_rounded_window(1155, 55, 190, 140, "Plants vs Brainrots Mango")
left = create_rounded_window(55, 790, 190, 140)
bottom = create_bottom_window()

def ensure_main_on_top():
    main.lift()
    main.attributes('-topmost', True)
    top.lower(main)
    left.lower(main)
    bottom.lower(main)

windows_visible = True

def toggle_windows():
    global windows_visible
    if windows_visible:
        main.withdraw()
        top.withdraw()
        left.withdraw()
        bottom.withdraw()
        windows_visible = False
        print("Windows hidden")
    else:
        main.deiconify()
        top.deiconify()
        left.deiconify()
        bottom.deiconify()
        ensure_main_on_top()
        windows_visible = True
        print("Windows shown")

def resize_roblox():
    try:
        roblox_windows = gw.getWindowsWithTitle("Roblox")
        if roblox_windows:
            roblox_window = roblox_windows[0]
            user32 = ctypes.windll.user32
            screen_width = user32.GetSystemMetrics(0)
            screen_height = user32.GetSystemMetrics(1)
            
            new_width = int(screen_width * 0.55)
            new_height = int(screen_height * 0.7)
            
            try:
                roblox_window.resizeTo(new_width, new_height)
            except Exception as e:
                print(f"Note: Could not resize Roblox window: {e}")
            
            x_position = (screen_width - new_width) // 2 - int(screen_width * 0.11)
            y_position = (screen_height - new_height) // 2
            
            try:
                roblox_window.moveTo(x_position, y_position)
            except Exception as e:
                print(f"Note: Could not move Roblox window: {e}")
            
            try:
                roblox_window.activate()
                print("Roblox window resized and activated!")
            except Exception as e:
                print(f"Note: Could not activate Roblox window: {e}")
    except Exception as e:
        print(f"Error resizing Roblox window: {e}")

def exit_program():
    print("Shutting down...")
    macro.stop()
    keyboard.unhook_all()
    main.quit()
    main.destroy()

keyboard.add_hotkey("h", toggle_windows)
keyboard.add_hotkey("q", exit_program)
keyboard.add_hotkey("f1", resize_roblox)
keyboard.add_hotkey("f2", macro.toggle)

print("Ready! Controls:")
print("F2 - Start/Stop macro")
print("H - Hide/show interface")  
print("Q - Quit application")
print("F1 - Resize Roblox window")

main.after(100, ensure_main_on_top)

def keep_windows_proper():
    ensure_main_on_top()
    main.after(1000, keep_windows_proper)

main.after(1000, keep_windows_proper)
main.mainloop()