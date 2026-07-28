import os
import sys
import yaml
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))
from nexus_tts.pipeline import TTSPipeline

p = TTSPipeline()

categories = {
    'emails': [
        "user@example.com", "admin@server.net", "info@company.co.uk",
        "hello@world.org", "first.last@domain.io", "contact123@site.gov",
        "support@service.app", "dev-team@project.dev", "name_surname@univ.edu",
        "a.b@c.d.com"
    ],
    'versions': [
        "v1.0", "v2.5.1", "version 3.0", "Update to v10.4.2",
        "Fixes in 4.5.1", "v0.9 beta", "Release 1.2", "v3.14.159",
        "v2.0.0", "v1"
    ],
    'currency': [
        "$100", "Cost is $5.50", "Budget: $1M", "Total $1.5B",
        "€50", "Paid €10.99", "£20", "Cost £5.50",
        "₹10,000", "Total ₹5 Lakh"
    ],
    'units': [
        "10 km/h", "5 m/s", "100 km", "50 kg", "20 cm",
        "5 mm", "10 mg", "500 ml", "60 sec", "5 min",
        "2 hr", "5 GB", "10 MB", "1 TB"
    ],
    'dates': [
        "12/05/2023", "01/01/2000", "31/10", "15/08/2024",
        "04/07", "25/12/2025", "11/11/11", "02/02/2022",
        "29/02/2024", "10/10/2020"
    ],
    'times': [
        "12:30", "14:00", "09:15", "23:59", "00:00",
        "1:05", "10:45", "18:30", "20:20", "2:10"
    ],
    'ratios': [
        "1:1", "16:9", "4:3", "3:2", "50:50",
        "2:1", "10:1", "100:1", "5:4", "21:9"
    ],
    'scientific': [
        "1e5", "2.5e-3", "5E10", "1.23e+4", "9.99E-9",
        "4e2", "3.14e0", "1e-10", "6.02e23", "1.6e-19"
    ],
    'powers': [
        "2^3", "10^6", "5^2", "x^2", "y^3",
        "a^b", "3^4", "4^5", "10^9", "2^10"
    ],
    'factorials': [
        "5!", "10!", "3!", "0!", "1!",
        "n!", "4!", "6!", "7!", "100!"
    ],
    'paths': [
        r"C:\Windows\System32", r"D:\Data\files", r"E:\Music\song.mp3",
        r"C:\MockUsers\Admin\Desktop\doc.pdf", r"F:\Backup\archive.zip",
        r"C:\Program Files\app.exe", r"D:\Projects\code\main.py",
        r"C:\Logs\error.log", r"E:\Temp\data.csv", r"C:\root"
    ],
    'urls': [
        "www.google.com", "www.github.com", "www.wikipedia.org",
        "www.apple.com", "www.microsoft.com", "www.amazon.com",
        "www.reddit.com", "www.youtube.com", "www.netflix.com",
        "www.spotify.com"
    ],
    'abbreviations': [
        "Dr. Smith", "Mr. Jones", "Mrs. White", "Ms. Green",
        "Prof. Plum", "Sr. Citizen", "Jr. Developer", "A vs. B",
        "St. Jude", "Main St."
    ],
    'apostrophes': [
        "I'm here", "You're late", "He's fast", "She's smart",
        "It's true", "We're ready", "They're gone", "Don't stop",
        "Can't do it", "Won't happen"
    ],
    'prosody': [
        "First, we go.", "- Item 1", "- Item 2", "1. First thing",
        "Wait (just a second) here.", "Hello... is it me?",
        "No—wait!", "Yes, but no.", "I like it because it's good.",
        "A; B; C."
    ],
    'emotion': [
        "[happy] I won!", "[sad] I lost.", "[angry] Stop it!",
        "[urgent] Run now!", "[serious] Focus.", "[excited] Wow!",
        "[happy] Good morning.", "[sad] Goodbye.", "[angry] No way.",
        "[urgent] Help!"
    ],
    'numbers': [
        "1000", "50000", "1000000", "1234", "9999",
        "1000000000", "25000", "123456", "987654321", "100"
    ],
    'fallback': [
        "Use the API.", "Write SQL.", "Parse JSON.", "Deploy on AWS.",
        "Read YAML.", "The GUI is broken.", "Use the CLI.",
        "Check the CPU.", "Upgrade the GPU.", "Install OS."
    ],
    'unicode': [
        "Café", "Naïve", "Jalapeño", "Façade", "Résumé",
        "El Niño", "Piñata", "Coup d'état", "Déjà vu",
        "Fiancé"
    ]
}

def generate():
    cat_dir = os.path.join(os.path.dirname(__file__), 'categories')
    os.makedirs(cat_dir, exist_ok=True)
    
    for cat_name, inputs in categories.items():
        test_cases = []
        prefix = cat_name.upper()[:4] # e.g. EMAI, VERS
        if cat_name == 'abbreviations': prefix = 'ABBR'
        elif cat_name == 'apostrophes': prefix = 'APOS'
        elif cat_name == 'currency': prefix = 'CURR'
        elif cat_name == 'factorials': prefix = 'FACT'
        elif cat_name == 'scientific': prefix = 'SCIE'
        elif cat_name == 'prosody': prefix = 'PROS'
        elif cat_name == 'fallback': prefix = 'FALL'
        elif cat_name == 'emotion': prefix = 'EMOT'
        elif cat_name == 'unicode': prefix = 'UNIC'
        elif cat_name == 'numbers': prefix = 'NUMB'
        elif cat_name == 'versions': prefix = 'VERS'
        elif cat_name == 'emails': prefix = 'EMAI'
        elif cat_name == 'units': prefix = 'UNIT'
        elif cat_name == 'dates': prefix = 'DATE'
        elif cat_name == 'times': prefix = 'TIME'
        elif cat_name == 'ratios': prefix = 'RATI'
        elif cat_name == 'powers': prefix = 'POWE'
        elif cat_name == 'paths': prefix = 'PATH'
        elif cat_name == 'urls': prefix = 'URLS'
        
        for i, text in enumerate(inputs):
            # Pad indices strictly (e.g. 10 files * 10 tests each is easy)
            # but wait, I want at least 10 tests, but `powers` has `x^2`, `a^b` which might not parse well since I only implemented numbers.
            # I will let the pipeline process them exactly as they are currently processed.
            # That's the definition of a baseline.
            expected = p.process(text)
            
            test_id = f"{prefix}_{str(i+1).zfill(3)}"
            test_cases.append({
                'id': test_id,
                'description': f"Baseline test for {cat_name} {i+1}",
                'input': text,
                'expected_output': expected
            })
            
        file_path = os.path.join(cat_dir, f"{cat_name}.yaml")
        with open(file_path, 'w', encoding='utf-8') as f:
            yaml.dump(test_cases, f, sort_keys=False, allow_unicode=True)
            
    print("Baseline generation complete.")

if __name__ == "__main__":
    generate()
