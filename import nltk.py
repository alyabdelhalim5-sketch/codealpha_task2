import tkinter as tk
from tkinter import scrolledtext
import nltk
import numpy as np
import torch
import torch.nn as nn
from nltk.stem.porter import PorterStemmer
import random

# تحميل أدوات NLTK
nltk.download('punkt', quiet=True)
nltk.download('punkt_tab', quiet=True)

stemmer = PorterStemmer()

# ========================================================
# 1. DATA & BRAIN (بيانات التدريب والنوايا)
# ========================================================
intents = [
    {
        "tag": "greeting",
        "patterns": ["Hi", "Hello", "Hey", "Is anyone there?", "Good day"],
        "responses": ["Hello! How can I help you today?", "Hey there! What can I do for you?", "Hi, welcome to CodeAlpha!"]
    },
    {
        "tag": "deadline",
        "patterns": ["When is the deadline?", "Last day to submit?", "Due date", "When does the internship end?"],
        "responses": ["The final submission deadline is June 30th, 2026 at 11:59 PM.", "You must submit all tasks before June 30th."]
    },
    {
        "tag": "certificate",
        "patterns": ["How to get certificate?", "Will I get an LOR?", "Where is my certificate?", "Internship certificate requirements"],
        "responses": ["You will receive your Certificate and LOR after submitting all tasks successfully before the deadline."]
    },
    {
        "tag": "goodbye",
        "patterns": ["Bye", "See you later", "Goodbye", "I am leaving"],
        "responses": ["Goodbye! Have a great day!", "Bye! Good luck with your tasks!", "See you soon!"]
    }
]

def tokenize(sentence): 
    return nltk.word_tokenize(sentence)

def stem(word): 
    return stemmer.stem(word.lower())

def bag_of_words(tokenized_sentence, all_words):
    tokenized_sentence = [stem(w) for w in tokenized_sentence]
    bag = np.zeros(len(all_words), dtype=np.float32)
    for idx, w in enumerate(all_words):
        if w in tokenized_sentence: 
            bag[idx] = 1.0
    return bag

all_words, tags, xy = [], [], []
for intent in intents:
    tag = intent['tag']
    tags.append(tag)
    for pattern in intent['patterns']:
        w = tokenize(pattern)
        all_words.extend(w)
        xy.append((w, tag))

# تم تصليح الأقواس هنا بنجاح 🌟
all_words = sorted(list(set([stem(w) for w in all_words if w not in ['?', '!', '.', ',']])))
tags = sorted(list(set(tags)))

X_train, y_train = [], []
for (pattern_sentence, tag) in xy:
    bag = bag_of_words(pattern_sentence, all_words)
    X_train.append(bag)
    y_train.append(tags.index(tag))

X_train, y_train = np.array(X_train), np.array(y_train)

# ========================================================
# 2. NEURAL NETWORK (هيكل الشبكة العصبية)
# ========================================================
class ChatNeuralNet(nn.Module):
    def __init__(self, input_size, hidden_size, num_classes):
        super(ChatNeuralNet, self).__init__()
        self.l1 = nn.Linear(input_size, hidden_size) 
        self.l2 = nn.Linear(hidden_size, hidden_size) 
        self.l3 = nn.Linear(hidden_size, num_classes)
        self.relu = nn.ReLU()
    
    def forward(self, x):
        out = self.l1(x)
        out = self.relu(out)
        out = self.l2(out)
        out = self.relu(out)
        out = self.l3(out)
        return out

device = torch.device('cuda' if torch.cuda.is_available() else 'cpu')
model = ChatNeuralNet(len(all_words), 8, len(tags)).to(device)
criterion = nn.CrossEntropyLoss()
optimizer = torch.optim.Adam(model.parameters(), lr=0.001)

# تدريب سريع جداً عند تشغيل البرنامج
for epoch in range(400):
    inputs = torch.from_numpy(X_train).to(device)
    labels = torch.from_numpy(y_train).to(dtype=torch.long).to(device)
    outputs = model(inputs)
    loss = criterion(outputs, labels)
    optimizer.zero_grad()
    loss.backward()
    optimizer.step()

model.eval()

def get_bot_response(user_text):
    if user_text.strip() == "": 
        return ""
    
    tokenized = tokenize(user_text)
    X = bag_of_words(tokenized, all_words)
    X = X.reshape(1, X.shape[0])
    X = torch.from_numpy(X).to(device)

    outputs = model(X)
    _, predicted = torch.max(outputs, dim=1)
    tag = tags[predicted.item()]

    probs = torch.softmax(outputs, dim=1)
    prob = probs[0][predicted.item()]

    if prob.item() > 0.75:
        for intent in intents:
            if tag == intent["tag"]:
                return random.choice(intent['responses'])
    return "I'm sorry, I don't fully understand. Can you rephrase that?"

# ========================================================
# 3. MODERN GUI DESIGN (تصميم واجهة الشات)
# ========================================================
class ChatGUI:
    def __init__(self):
        self.window = tk.Tk()
        self.window.title("CodeAlpha AI Chatbot Pro")
        self.window.geometry("450x550")
        self.window.configure(bg="#1e1e2e") 
        
        header = tk.Label(self.window, text="🤖 CodeAlpha Support Bot", font=("Helvetica", 14, "bold"), bg="#252538", fg="#cdd6f4", padx=10, pady=10)
        header.pack(fill=tk.X)
        
        self.chat_display = scrolledtext.ScrolledText(self.window, font=("Helvetica", 11), bg="#181825", fg="#cdd6f4", wrap=tk.WORD, state=tk.DISABLED)
        self.chat_display.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        bottom_frame = tk.Frame(self.window, bg="#1e1e2e")
        bottom_frame.pack(fill=tk.X, padx=10, pady=10)
        
        self.msg_entry = tk.Entry(bottom_frame, font=("Helvetica", 12), bg="#313244", fg="#cdd6f4", insertbackground="white", relief=tk.FLAT)
        self.msg_entry.pack(side=tk.LEFT, fill=tk.X, expand=True, ipady=8, padx=(0, 10))
        
        # تم تصليح تفعيل زرار الـ Enter هنا 🌟
        self.msg_entry.bind("<Return>", self.on_enter_pressed)
        
        send_button = tk.Button(bottom_frame, text="Send ➔", font=("Helvetica", 11, "bold"), bg="#89b4fa", fg="#11111b", activebackground="#b4befe", relief=tk.FLAT, command=self.send_message)
        send_button.pack(side=tk.RIGHT, ipady=5, ipadx=15)
        
        self.display_message("Chatbot", "Hello! I am your AI Assistant. Ask me anything about CodeAlpha internships!")

    def on_enter_pressed(self, event):
        self.send_message()

    def send_message(self):
        user_text = self.msg_entry.get().strip()
        if not user_text: 
            return
        
        self.msg_entry.delete(0, tk.END)
        self.display_message("You", user_text)
        
        bot_reply = get_bot_response(user_text)
        self.window.after(300, lambda: self.display_message("Chatbot", bot_reply))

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
    app = ChatGUI()
    app.run()                                
