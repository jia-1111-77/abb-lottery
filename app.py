import os
import random
from flask import Flask, render_template, request, jsonify

app = Flask(__name__)
app.secret_key = os.environ.get('SECRET_KEY', 'abb_lottery_secret_2024')

data_store = {
    'drawn_lots': {},
    'assigned_projects': set()
}

PROCESSES = [
    {"name": "R&D(Marine System)", "responsible": "Eason Xiong"},
    {"name": "R&D", "responsible": "Billy Li"},
    {"name": "Marine Sales", "responsible": "Ming Liu / Willa Fei"},
    {"name": "Marine Project Execution", "responsible": "Robin-Yang Shen"},
    {"name": "Engineering (Frank)", "responsible": "Frank-Lei Zhou"},
    {"name": "Automation", "responsible": "WeiMing Han"},
    {"name": "Commissioning (Walker)", "responsible": "Walker-Hua Fang"},
    {"name": "Warranty (Rocky)", "responsible": "Rocky Yu"},
    {"name": "Sales (Jeff-YiMan)", "responsible": "Jeff-YiMan Zhu"},
    {"name": "Project Execution (Allen)", "responsible": "Allen-Chuchen Ye"},
    {"name": "Engineering (Tony)", "responsible": "Tony-Xiaogang Jiang"},
    {"name": "Commissioning (Ben-Yin)", "responsible": "Ben-Yin Yao"},
    {"name": "Warranty (David)", "responsible": "David Ma"},
    {"name": "Sales (Robert)", "responsible": "Robert Luo"},
    {"name": "Project Execution (Mike)", "responsible": "Mike Wang"},
    {"name": "Engineering (Craig)", "responsible": "Craig Xiong"},
    {"name": "Commissioning (Kevin-Xin)", "responsible": "Kevin-Xin Qin"},
    {"name": "Warranty (Chuan)", "responsible": "Chuan Lv"},
    {"name": "Service (Charin)", "responsible": "Charin Liu"},
    {"name": "Service (Jianlong)", "responsible": "Jianlong Yang"},
    {"name": "Service (Kevin-Xin)", "responsible": "Kevin-Xin Qin"},
    {"name": "Quality and continues improvement 7/17", "responsible": "Zhanfeng Ye"},
    {"name": "Purchasing", "responsible": "Feixiong Chai"},
    {"name": "Production", "responsible": "Zhiliang Wang"}
]

REVIEWERS = [
    "Eason Xiong", "Billy Li", "Ming Liu/Willa Fei", "Robin-Yang Shen",
    "Frank-Lei Zhou", "WeiMing Han", "Walker-Hua Fang", "Rocky Yu",
    "Jeff-YiMan Zhu", "Allen-Chuchen Ye", "Tony-Xiaogang Jiang", "Ben-Yin Yao",
    "David Ma", "Robert Luo", "Mike Wang", "Craig Xiong",
    "Kevin-Xin Qin", "Chuan Lv", "Charin Liu", "Jianlong Yang",
    "Zhanfeng Ye", "Feixiong Chai", "Zhiliang Wang", "Spencer Xu"
]

RESTRICTIONS = {
    "Eason Xiong": [0], "Billy Li": [1], "Ming Liu/Willa Fei": [2],
    "Robin-Yang Shen": [3], "Frank-Lei Zhou": [4], "WeiMing Han": [5],
    "Walker-Hua Fang": [6], "Rocky Yu": [7], "Jeff-YiMan Zhu": [8],
    "Allen-Chuchen Ye": [9], "Tony-Xiaogang Jiang": [10], "Ben-Yin Yao": [11],
    "David Ma": [12], "Robert Luo": [13], "Mike Wang": [14], "Craig Xiong": [15],
    "Kevin-Xin Qin": [16, 20], "Chuan Lv": [17], "Charin Liu": [18],
    "Jianlong Yang": [19], "Zhanfeng Ye": [21], "Feixiong Chai": [22],
    "Zhiliang Wang": [23], "Spencer Xu": []
}

ADMIN_PASSWORD = os.environ.get('ADMIN_PASSWORD', '888888')

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/api/init')
def get_init():
    """一次性返回所有初始化数据"""
    return jsonify({
        'reviewers': REVIEWERS,
        'processes': PROCESSES,
        'restrictions': RESTRICTIONS,
        'drawn': list(data_store['drawn_lots'].keys())
    })

@app.route('/api/draw', methods=['POST'])
def draw_lot():
    data = request.json
    reviewer = data.get('reviewer')
    if not reviewer or reviewer not in REVIEWERS:
        return jsonify({'error': '无效的审核人'}), 400
    if reviewer in data_store['drawn_lots']:
        return jsonify({'error': '你已经抽过签了，不能重复抽签！'}), 400
    restricted = set(RESTRICTIONS.get(reviewer, []))
    available = [i for i in range(len(PROCESSES))
                 if i not in data_store['assigned_projects'] and i not in restricted]
    if not available:
        return jsonify({'error': '没有可用的流程！'}), 400
    idx = random.choice(available)
    data_store['drawn_lots'][reviewer] = idx
    data_store['assigned_projects'].add(idx)
    return jsonify({'success': True, 'reviewer': reviewer, 'project': PROCESSES[idx]})

@app.route('/api/results')
def get_results():
    results = [{'reviewer': r, 'project': PROCESSES[i]} for r, i in data_store['drawn_lots'].items()]
    return jsonify({'results': results, 'completed': len(results), 'total': len(REVIEWERS)})

@app.route('/api/admin/reset', methods=['POST'])
def admin_reset():
    if request.json.get('password') != ADMIN_PASSWORD:
        return jsonify({'error': '密码错误'}), 401
    data_store['drawn_lots'].clear()
    data_store['assigned_projects'].clear()
    return jsonify({'success': True})

if __name__ == '__main__':
    port = int(os.environ.get('PORT', 5000))
    app.run(host='0.0.0.0', port=port, debug=False)
