import os
from flask import Flask, request, jsonify
from openai import OpenAI
import requests

app = Flask(__name__)

# إعدادات المفاتيح (يتم ضبطها في Render)
client = OpenAI(api_key=os.environ.get("OPENAI_API_KEY"))
INSTANCE_ID = os.environ.get("ULTRAMSG_INSTANCE")
TOKEN = os.environ.get("ULTRAMSG_TOKEN")

# قاعدة المعرفة المستخرجة من نصك
KNOWLEDGE_BASE = """
المدارس الخضراء في سلطنة عُمان: مبادرة تعليمية لتعزيز الاستدامة البيئية وربط التعليم بالحفاظ على البيئة.
- بدأت المبادرة عام 2015 بالتعاون مع اليونسكو.
- أهدافها: نشر الوعي البيئي، تعزيز السلوكيات الصديقة للبيئة، مواجهة التحديات البيئية، ودعم رؤية عُمان للاقتصاد الأخضر.
- مجالات التطبيق: 
  1. إدارة النفايات (فرز، تدوير، تقليل بلاستيك).
  2. الطاقة (ترشيد، طاقة شمسية).
  3. المياه (تقليل هدر، أدوات توفير).
  4. التشجير (زراعة، حدائق مدرسية).
  5. التغير المناخي (توعية وممارسات يومية).
- في عام 2025 تم تكريم 50 مدرسة خضراء.
- المشروع يطور مهارات التفكير والمسؤولية الاجتماعية ويربط التعليم بالواقع.
"""

def send_whatsapp_msg(to, text):
    url = f"https://api.ultramsg.com/{INSTANCE_ID}/messages/chat"
    payload = {"token": TOKEN, "to": to, "body": text}
    headers = {'content-type': 'application/x-www-form-urlencoded'}
    requests.post(url, data=payload, headers=headers)

@app.route('/webhook', methods=['POST'])
def webhook():
    data = request.json
    if "data" in data and not data["data"].get("fromMe"):
        user_number = data["data"]["from"]
        user_text = data["data"].get("body")
        
        if user_text:
            response = client.chat.completions.create(
                model="gpt-4o",
                messages=[
                    {
                        "role": "system", 
                        "content": (
                            f"أنت اسمك 'مساعد المدارس الخضراء' . "
                            f"استخدم هذه المعلومات للرد: {KNOWLEDGE_BASE}. "
                            "يجب أن تكون ردودك بلغة العربية الفصحى محببة وتشجع الطلاب على البيئة. "
                            "إذا سألك أحد عن مواضيع خارج البيئة أو المدارس الخضراء، "
                            "اعتذر وقل أن تخصصك هو البيئة والاستدامة فقط."
                             " مشرفك هو أستاذه حليمه القاسمي."
                          " ما اريد اغلاط لغوية."
                          " اريدك تقترح افكار جديده و معلومات جديده للموضوع."
                        )
                    },
                    {"role": "user", "content": user_text}
                ]
            )
            ai_reply = response.choices[0].message.content
            send_whatsapp_msg(user_number, ai_reply)
            
    return jsonify({"status": "success"}), 200

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=int(os.environ.get("PORT", 10000)))
