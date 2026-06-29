import tkinter as tk
from tkinter import scrolledtext
import google.generativeai as genai

# ========================================================
# 1. CONNECTING TO THE SUPER BRAIN (الربط بذكاء جوجل)
# ========================================================
# ⚠️ حط مفتاح الـ API بتاعك هنا بين علامات التنصيص
GOOGLE_API_KEY = "ضع_هنا_مفتاح_الـ_API_الخاص_بـك"
genai.configure(api_key=GOOGLE_API_KEY)

# اخترنا موديل Gemini 1.5 Flash لأنه سريع جداً وممتاز للشات
model = genai.GenerativeModel('gemini-1.5-flash')

def get_bot_response(user_text):
    if user_text.strip() == "": 
        return ""
    
    try:
        # بنطلب من الموديل يتصرف كـ مساعد لـ CodeAlpha في بداية الكلام (System Prompting)
        prompt = f"You are a helpful AI assistant for an internship platform called CodeAlpha. Answer this question naturally: {user_text}"
        
        # إرسال السؤال للسيرفر واستقبال الإجابة فوراً
        response = model.generate_content(prompt)
        return response.text
    except Exception as e:
        return f"⚠️ Error connecting to Gemini: Make sure your API Key is correct."

# ========================================================
# 2. MODERN GUI DESIGN (نفس واجهتك الجميلة المعتمدة)
# ========================================================
class SmartChatGUI:
    def __init__(self):
        self.window = tk.Tk()
        self.window.title("CodeAlpha Omni-Brain Chatbot")
        self.window.geometry("450x550")
        self.window.configure(bg="#1e1e2e") 
        
        header = tk.Label(self.window, text="🧠 CodeAlpha Smart AI", font=("Helvetica", 14, "bold"), bg="#252538", fg="#cdd6f4", padx=10, pady=10)
        header.pack(fill=tk.X)
        
        self.chat_display = scrolledtext.ScrolledText(self.window, font=("Helvetica", 11), bg="#181825", fg="#cdd6f4", wrap=tk.WORD, state=tk.DISABLED)
        self.chat_display.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        bottom_frame = tk.Frame(self.window, bg="#1e1e2e")
        bottom_frame.pack(fill=tk.X, padx=10, pady=10)
        
        self.msg_entry = tk.Entry(bottom_frame, font=("Helvetica", 12), bg="#313244", fg="#cdd6f4", insertbackground="white", relief=tk.FLAT)
        self.msg_entry.pack(side=tk.LEFT, fill=tk.X, expand=True, ipady=8, padx=(0, 10))
        self.msg_entry.bind("<Return>", self.on_enter_pressed)
        
        send_button = tk.Button(bottom_frame, text="Send ➔", font=("Helvetica", 11, "bold"), bg="#89b4fa", fg="#11111b", activebackground="#b4befe", relief=tk.FLAT, command=self.send_message)
        send_button.pack(side=tk.RIGHT, ipady=5, ipadx=15)
        
        self.display_message("Chatbot", "Hello! I am now upgraded with Gemini LLM. You can ask me absolutely ANYTHING in any language!")

    def on_enter_pressed(self, event):
        self.send_message()

    def send_message(self):
        user_text = self.msg_entry.get().strip()
        if not user_text: 
            return
        
        self.msg_entry.delete(0, tk.END)
        self.display_message("You", user_text)
        
        # البوت هيرد بالذكاء الخارق دلوقتي
        bot_reply = get_bot_response(user_text)
        self.window.after(100, lambda: self.display_message("Chatbot", bot_reply))

    def display_message(self, sender, text):
        self.chat_display.config(state=tk.NORMAL)
        if sender == "You":
            self.chat_display.insert(tk.END, f"👤 You:\n {text}\n\n")
        else:
            self.chat_display.insert(tk.END, f"🤖 Chatbot:\n {text}\n\n")
        self.chat_display.config(state=tk.DISABLED)
        self.chat_display.yview(tk.END)

    def run(self):
        self.window.mainloop()

if __name__ == "__main__":
    app = SmartChatGUI()
    app.run()