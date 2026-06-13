import base64
import io
from flask import Flask, render_template, request, jsonify
from flask_cors import CORS
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

app = Flask(__name__)
# Enable CORS so the user can open index.html via VSCode Live Server and still connect to this backend!
CORS(app)

def run_svir_simulation(N, I0, beta, alpha, gamma, days):
    dt = 0.1
    steps = int(days / dt)
    
    S, I, V, R = N - I0, I0, 0, 0
    
    S_out, I_out, V_out, R_out = [S], [I], [V], [R]
    
    for t in range(1, steps + 1):
        # SVIR equations
        dS = -beta * S * I / N
        dI = beta * S * I / N - (alpha + gamma) * I
        dV = alpha * I
        dR = gamma * I
        
        S += dS * dt
        I += dI * dt
        V += dV * dt
        R += dR * dt
        


































        
        # Save daily results
        if t % int(1/dt) == 0:
            S_out.append(max(0, S))
            I_out.append(max(0, I))
            V_out.append(max(0, V))
            R_out.append(max(0, R))
            
    return S_out, I_out, V_out, R_out

def get_matplotlib_graph(S, I, V, R, days, is_dark=False):
    t = range(days + 1)
    
    bg_color = '#1e1e1e' if is_dark else '#ffffff'
    text_color = '#e2e8f0' if is_dark else '#333333'
    grid_color = '#33334d' if is_dark else '#e0e0e0'
    
    fig, ax = plt.subplots(figsize=(6, 4))
    fig.patch.set_facecolor(bg_color)
    ax.set_facecolor(bg_color)
    
    ax.plot(t, S, label='Susceptible (S)', color='#3b82f6', linewidth=2)
    ax.plot(t, I, label='Infected (I)', color='#ef4444', linewidth=2)
    ax.plot(t, V, label='Verified (V)', color='#10b981', linewidth=2)
    ax.plot(t, R, label='Recovered (R)', color='#f59e0b', linewidth=2)
    
    ax.set_title('Matplotlib SVIR Graph', color=text_color)
    ax.set_xlabel('Time (Days)', color=text_color)
    ax.set_ylabel('Population', color=text_color)
    
    ax.tick_params(colors=text_color)
    for spine in ax.spines.values():
        spine.set_color(grid_color)
        
    ax.legend(facecolor=bg_color, edgecolor=grid_color, labelcolor=text_color)
    ax.grid(True, alpha=0.5, color=grid_color)
    plt.tight_layout()
    
    buf = io.BytesIO()
    plt.savefig(buf, format='png', dpi=100)
    buf.seek(0)
    plt.close()
    
    return base64.b64encode(buf.read()).decode('utf-8')

@app.route('/simulate', methods=['POST'])
def simulate():
    try:
        data = request.get_json(force=True)
        N = float(data.get('total_users', 10000))
        I0 = float(data.get('initial_infected', 10))
        beta = float(data.get('spread_prob', 0.5))
        alpha = float(data.get('verify_rate', 0.1))
        gamma = float(data.get('recovery_rate', 0.1))
        days = int(data.get('days', 50))
        is_dark = data.get('dark_mode', False)
        
        S, I, V, R = run_svir_simulation(N, I0, beta, alpha, gamma, days)
        
        R0 = beta / (alpha + gamma) if (alpha + gamma) > 0 else float('inf')
        
        plot_b64 = get_matplotlib_graph(S, I, V, R, days, is_dark)
        
        return jsonify({
            'S': S,
            'I': I,
            'V': V,
            'R': R,
            'R0': round(R0, 2),
            'plot_b64': plot_b64,
            'days': list(range(days + 1))
        })
    except Exception as e:
        print(f"Error during simulation: {e}")
        return jsonify({"error": str(e)}), 500

@app.route('/')
def index():
    return render_template('index.html')

if __name__ == '__main__':
    # Running on 0.0.0.0 makes it accessible to localhost and 127.0.0.1
    app.run(host='0.0.0.0', debug=True, port=5000)