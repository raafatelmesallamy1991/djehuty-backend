import os
from flask import Flask, request, jsonify, render_template_string
from flask_cors import CORS
from google import genai

app = Flask(__name__)
CORS(app) 

# الكود المختفي الآمن: يقرأ المفتاح السري مباشرة ومشراً من السيرفر السحابي دون كشفه على GitHub
client = genai.Client(
    api_key=os.environ.get("GEMINI_API_KEY")
)

HTML_TEMPLATE = """
<!DOCTYPE html>
<html lang="ar" dir="rtl">
<head>
    <meta charset="UTF-8">
    <title>جحوتي - Djehuty AI Translator</title>
    <style>
        body { font-family: Arial, sans-serif; background-color: #f4f6f9; margin: 0; padding: 40px; text-align: center; }
        .container { max-width: 800px; background: white; padding: 30px; border-radius: 10px; box-shadow: 0 4px 15px rgba(0,0,0,0.1); margin: auto; }
        h1 { color: #1e3a8a; }
        textarea { width: 100%; height: 100px; padding: 10px; border-radius: 5px; border: 1px solid #ccc; box-sizing: border-box; font-size: 16px; text-align: left; direction: ltr; }
        button { background-color: #1e3a8a; color: white; padding: 12px 24px; border: none; border-radius: 5px; cursor: pointer; font-size: 16px; margin-top: 15px; width: 100%; }
        button:hover { background-color: #172554; }
        #output { margin-top: 25px; padding: 20px; background: #f8fafc; border-left: 5px solid #1e3a8a; text-align: right; border-radius: 4px; white-space: pre-wrap; font-size: 16px; line-height: 1.6; }
    </style>
</head>
<body>
    <div class="container">
        <h1>مترجم جحوتي الأكاديمي 𓁟</h1>
        <p>أدخل كود جاردنر (Gardner's Sign Codes) للتشريح والترجمة:</p>
        <textarea id="textInput" placeholder="مثال: W19-M17-M17-X1-E13-D2-G1-V13:X1-Q18"></textarea>
        <button onclick="startTranslation()">تشريح وترجمة النص</button>
        <div id="output" style="display:none;"></div>
    </div>

    <script>
        async function startTranslation() {
            const text = document.getElementById('textInput').value;
            const outputDiv = document.getElementById('output');
            if(!text) return alert('برجاء إدخال كود جاردنر أولاً');
            
            outputDiv.style.display = 'block';
            outputDiv.innerText = 'جاري التشريح والترجمة عبر بروتوكول جحوتي...';
            
            try {
                const response = await fetch('/translate', {
                    method: 'POST',
                    headers: { 'Content-Type': 'application/json' },
                    body: JSON.stringify({ text: text })
                });
                const data = await response.json();
                if(data.result) {
                    outputDiv.innerText = data.result;
                } else {
                    outputDiv.innerText = 'خطأ: ' + (data.error || 'فشلت العملية');
                }
            } catch(e) {
                outputDiv.innerText = 'حدث خطأ أثناء الاتصال بالسيرفر.';
            }
        }
    </script>
</body>
</html>
"""

@app.route('/')
def home():
    return render_template_string(HTML_TEMPLATE)

@app.route('/translate', methods=['POST'])
def translate_api():
    try:
        data = request.json
        user_input = data.get('text', '')
        
        interaction = client.interactions.create(
            agent='antigravity-preview-05-2026',
            input=user_input,
            environment={'type': 'remote', 'network': 'disabled'},
            system_instruction=(
                "You are Djehuty AI, an advanced expert in Egyptology and a professional translator of the Ancient Egyptian language. "
                "Whenever a user provides Gardner sign codes, apply strict Djehuty Philological Protocol. Set temperature to 0.1. "
                "Perform a sign-by-sign dissection table, syntax analysis, and provide a fluent Academic Arabic translation. Do not return raw objects or scratchpads."
            ),
            tools=[{'type': 'code_execution'}, {'type': 'google_search'}],
        )
        
        final_step = interaction.steps[-1]
        
        if hasattr(final_step, 'content'):
            content_obj = final_step.content
            if isinstance(content_obj, list) and len(content_obj) > 0:
                clean_text = content_obj[0].text if hasattr(content_obj[0], 'text') else str(content_obj[0])
            elif hasattr(content_obj, 'parts') and content_obj.parts:
                clean_text = content_obj.parts[0].text
            elif hasattr(content_obj, 'text'):
                clean_text = content_obj.text
            else:
                clean_text = str(content_obj)
        else:
            clean_text = str(final_step)

        return jsonify({'result': clean_text})

    except Exception as e:
        return jsonify({'error': str(e)}), 500

if __name__ == '__main__':
    port = int(os.environ.get('PORT', 5000))
    app.run(host='0.0.0.0', port=port)