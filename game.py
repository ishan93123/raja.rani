from flask import Flask, render_template_string, request, redirect, url_for, session
import random
import os

app = Flask(__name__)
app.secret_key = os.environ.get("SECRET_KEY", "raja_rani_secret")

# ग्लोबल वेरिएबल्स (लॉजिक सही रखने के लिए)
players = []
roles = {}
game_started = False
chor = None

HTML_HOME = '''
<h2 style="text-align:center">🏰 Raja Rani Chor Sipahi 🏰</h2>
<div style="max-width:400px;margin:auto;text-align:center">
<form method="POST" action="/join">
    <input name="name" placeholder="Apna naam likho" required style="padding:10px;width:80%">
    <br><br><input type="submit" value="Join Game" style="padding:10px 20px">
</form>
<p>Players joined: {{players_count}}/4</p>
</div>
'''

HTML_LOBBY = '''
<div style="max-width:400px;margin:auto;text-align:center;margin-top:50px">
<h2>Lobby</h2>
<p>Tum ho: <b>{{name}}</b></p>
<p>Joined players:</p>
<ul>{% for p in players %}<li>{{p}}</li>{% endfor %}</ul>
<p style="color:blue;">Host game start karega jab 4 log ho jayein...</p>
</div>
<script>
    // हर 2 सेकंड में चेक करेगा कि गेम स्टार्ट हुआ या नहीं
    setInterval(() => {
        fetch('/check_status')
            .then(res => res.json())
            .then(data => {
                if(data.started) {
                    window.location.href = "/role";
                } else {
                    location.reload();
                }
            });
    }, 2000);
</script>
'''

HTML_ROLE = '''
<div style="text-align:center;margin-top:50px">
<h2>Game Started!</h2>
<h1 style="font-size:40px; color: #4CAF50;">{{role}}</h1>
{% if role == 'CHOR' %}
<p style="color:red;font-size:20px">Chupke se khelna! Pakde mat jana.</p>
{% elif role == 'RAJA' %}
<p style="font-size:18px">Raja ho. Sipahi se pucho "Chor kon hai?"</p>
{% elif role == 'SIPAHI' %}
<p style="font-size:18px">Sipahi ho. Raja ko batao Chor kaun hai.</p>
{% else %}
<p style="font-size:18px">Game enjoy karo. Rani ho aap!</p>
{% endif %}
<br><br>
<a href="/lobby">Back to Lobby / Refresh</a>
</div>
'''

HTML_HOST = '''
<div style="max-width:500px;margin:auto;margin-top:30px">
<h2>Host Panel</h2>
<p>Status: <b>{{'Started' if game_started else 'Waiting for players...'}}</b></p>
<p>Players: {{players}}</p>
{% if game_started %}
<h3 style="color:red">Secret Info (Only for Host):</h3>
<p><b>Chor hai:</b> <span style="background-color:black;color:black;" onclick="this.style.color='white'">{{chor}} (Click to reveal)</span></p>
<p><b>All Roles:</b></p>
<ul>{% for p,r in roles.items() %}<li>{{p}} : {{r}}</li>{% endfor %}</ul>
<br>
<form method="POST" action="/reset">
    <input type="submit" value="Reset Game" style="padding:10px; background-color:red; color:white; border:none; cursor:pointer;">
</form>
{% else %}
<p>4 players join karne par Start button dabao (Current: {{players|length}})</p>
<form method="POST" action="/start">
    <input type="submit" value="Start Game" style="padding:10px 20px; background-color:green; color:white; border:none; cursor:pointer;">
</form>
{% endif %}
</div>
<script>if(!{{game_started|lower}}) { setTimeout(()=>location.reload(), 2000); }</script>
'''

@app.route('/')
def home():
    return render_template_string(HTML_HOME, players_count=len(players))

@app.route('/join', methods=['POST'])
def join():
    global players, game_started
    name = request.form['name'].strip()
    if name and name not in players and not game_started and len(players) < 4:
        players.append(name)
    session['name'] = name
    return redirect(url_for('lobby'))

@app.route('/lobby')
def lobby():
    name = session.get('name')
    if not name or name not in players:
        return redirect(url_for('home'))
    if game_started:
        return redirect(url_for('role'))
    return render_template_string(HTML_LOBBY, name=name, players=players)

@app.route('/role')
def role():
    name = session.get('name')
    if not name or not game_started:
        return redirect(url_for('lobby'))
    role = roles.get(name, "Public")
    return render_template_string(HTML_ROLE, role=role)

@app.route('/check_status')
def check_status():
    return {"started": game_started}

@app.route('/host')
def host():
    return render_template_string(HTML_HOST, players=players, game_started=game_started, roles=roles, chor=chor)

@app.route('/start', methods=['POST'])
def start():
    global game_started, roles, chor, players
    if len(players) == 4 and not game_started:
        role_list = ['RAJA', 'RANI', 'SIPAHI', 'CHOR']
        random.shuffle(role_list)
        roles = dict(zip(players, role_list))
        chor = [p for p, r in roles.items() if r == 'CHOR'][0]
        game_started = True
    return redirect(url_for('host'))

@app.route('/reset', methods=['POST'])
def reset():
    global game_started, roles, chor, players
    players = []
    roles = {}
    game_started = False
    chor = None
    return redirect(url_for('host'))

if __name__ == '__main__':
    # Render अपने आप पोर्ट (Port) असाइन करता है, इसलिए यह बदलाव ज़रूरी है
    port = int(os.environ.get("PORT", 5000))
    app.run(host="0.0.0.0", port=port)