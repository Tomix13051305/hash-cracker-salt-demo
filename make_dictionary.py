"""Genere: dictionary.txt ar 4500 testa parolem (pedeja = merka parole)."""
import random

random.seed(2024)

prefixes = ["mega", "ultra", "super", "our", "the", "best", "my", "cyber"]
words = ["Neural", "dragon", "phishing", "malware", "Redis", "Module", "peanut",
         "Ranger", "cookie", "Tiktok", "Wednesday", "array", "monday", "Football",
         "linkedin", "Purple", "Summer", "Winter", "Skiing", "Linux", "sunshine",
         "hunter", "tigger", "cheese", "payload", "jason", "Hacker", "Harry",
         "Master", "november", "python", "socket", "tuesday", "Hello", "Decrypt",
         "Friday", "Matrix", "Baseball", "Starwars", "Oracle", "Java", "Snapchat",
         "Gateway", "daniel", "April", "Phoenix", "black", "Access", "monkey",
         "George", "hacking", "support", "Session", "Protocol", "silver", "Port",
         "Midnight", "malware", "banana", "Secret", "Admin", "hockey", "Bailey",
         "Github", "Ubuntu", "march", "Marina", "ranger", "Python", "richard",
         "joshua", "Thunder", "flask", "Dragon", "spring", "Runner", "Morning",
         "batman", "Github", "January", "tennis", "Internet", "august", "Function"]
suffixes = ["123", "321", "12345", "654321", "1", "12", "21", "2024", "4321",
            "007", "911", "99", "2025", "100327", "123123", "456", "789"]
symbols = ["!", "#", "$", "@", "", "", ""]

seen = set()
out = []
while len(out) < 4499:
    w = random.choice(prefixes) + random.choice(words) + random.choice(suffixes) + random.choice(symbols)
    if w not in seen:
        seen.add(w)
        out.append(w)

out.append("Vasara2024!")  # merka parole, pozicija #4500

with open("dictionary.txt", "w", encoding="utf-8") as f:
    f.write("\n".join(out) + "\n")

print(f"dictionary.txt: {len(out)} paroles, pedeja = {out[-1]}")
