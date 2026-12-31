"""Translation quality check against the running API: uv run eval.py"""
import re, time
import httpx

# (language, source, reference, regexes that must ALL match a correct translation)
CASES = [
    ("Bengali", "আমি আজ অফিসে যাব না।", "I will not go to the office today.", [r"not|won't", "office", "today"]),
    ("Bengali", "টিকিটের দাম ৫০০ টাকা।", "The ticket price is 500 taka.", ["ticket", "500", "taka"]),
    ("Bengali", "আমার ফ্লাইট বাতিল হয়েছে, আমি টাকা ফেরত চাই।", "My flight was cancelled, I want a refund.", ["flight", "cancel", "refund|money back"]),
    ("Hindi", "कृपया मुझे कल सुबह फोन मत करना।", "Please do not call me tomorrow morning.", ["not|don't", "call|phone", "tomorrow"]),
    ("Hindi", "होटल स्टेशन से 3 किलोमीटर दूर है।", "The hotel is 3 km from the station.", ["hotel", "from the (train |railway )?station", "3|three"]),
    ("Urdu", "مجھے دو کمرے چاہئیں۔", "I need two rooms.", ["two|2", "room"]),
    ("Arabic", "لا أستطيع الحضور غداً لأنني مريض.", "I can't come tomorrow because I am sick.", ["can't|cannot|not|unable", "tomorrow", "sick|ill"]),
    ("Arabic", "أين أقرب مستشفى؟", "Where is the nearest hospital?", ["where", "near|clos", "hospital"]),
    ("Chinese", "这家餐厅的菜不好吃，但是服务很好。", "The food at this restaurant is not good, but the service is great.", ["not|bad|n't", "service", "restaurant"]),
    ("Japanese", "会議は来週の月曜日に延期されました。", "The meeting was postponed to next Monday.", ["meeting", "postpone|delay|reschedul|moved|pushed", "monday"]),
    ("Korean", "저는 고기를 먹지 않아요.", "I don't eat meat.", ["not|don't", "meat"]),
    ("Spanish", "No tengo dinero para pagar el alquiler.", "I don't have money to pay the rent.", ["no|not|don't", "money", "rent"]),
    ("French", "Le train de 18h30 est déjà parti.", "The 18:30 train has already left.", ["train", "already", "left|depart|gone"]),
    ("German", "Der Arzt sagt, dass ich nicht rauchen darf.", "The doctor says I must not smoke.", ["doctor", "not|can't|cannot", "smok"]),
    ("Russian", "Мой брат старше меня на пять лет.", "My brother is five years older than me.", ["brother", "older", "five|5"]),
    ("Turkish", "Bagajım kayboldu, bana yardım eder misiniz?", "My luggage is lost, can you help me?", ["luggage|baggage|bag|suitcase", "lost|missing", "help"]),
    ("Portuguese", "Que horas o museu fecha?", "What time does the museum close?", ["what time|when", "museum", "close"]),
    ("Swahili", "Ninahitaji maji ya kunywa.", "I need drinking water.", ["need|want", "water"]),
    ("Vietnamese", "Tôi bị dị ứng với đậu phộng.", "I am allergic to peanuts.", ["allerg", "peanut"]),
    ("Thai", "ห้องน้ำอยู่ที่ไหน", "Where is the toilet?", ["where", "toilet|bathroom|restroom"]),
]

if __name__ == "__main__":
    good = caught = 0
    for lang, src, ref, must in CASES:
        t = time.time()
        r = httpx.post("http://localhost:8001/translate", json={"text": src}, timeout=120).raise_for_status().json()
        ok = all(re.search(rf"\b(?:{m})", r["translation"], re.I) for m in must)
        good += ok
        caught += not ok and not r["passed_checks"]
        print(f"{'OK ' if ok else 'BAD'} {time.time()-t:4.1f}s {lang}: {r['translation']}")
        if not ok or r["problems"]:
            print(f"      expected: {ref} | flagged: {r['problems'] or 'no'}")
    print(f"\ncorrect {good}/{len(CASES)}, wrong ones caught by checks {caught}/{len(CASES)-good}")
