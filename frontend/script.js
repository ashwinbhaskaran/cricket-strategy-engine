let chart;

async function predictMatch() {

    const overs = parseFloat(document.getElementById("overs").value);
    const runs = parseInt(document.getElementById("runs").value);
    const wickets = parseInt(document.getElementById("wickets").value);
    const target = parseInt(document.getElementById("target").value);

    const resultDiv = document.getElementById("result");
    const strategyBox = document.getElementById("strategyBox");

    // Validation
    if (isNaN(overs) || isNaN(runs) || isNaN(wickets) || isNaN(target)) {
        resultDiv.innerHTML = "⚠ Please fill all fields.";
        return;
    }

    if (overs <= 0 || overs > 20) {
        resultDiv.innerHTML = "⚠ Overs must be between 0.1 and 20.";
        return;
    }

    if (wickets < 0 || wickets > 10) {
        resultDiv.innerHTML = "⚠ Wickets must be between 0 and 10.";
        return;
    }

    if (runs >= target) {
        resultDiv.innerHTML = "🏆 Target already achieved!";
        return;
    }

    resultDiv.innerHTML = "⏳ Predicting match outcome...";

    const run_rate = (runs / overs).toFixed(2);

    const ballsRemaining = Math.floor((20 - overs) * 6);
    const runsRemaining = target - runs;

    let requiredRunRate = 0;

    if (ballsRemaining > 0) {
        requiredRunRate = (runsRemaining / (ballsRemaining / 6)).toFixed(2);
    }

    const payload = {
        overs: overs,
        runs: runs,
        wickets: wickets,
        run_rate: parseFloat(run_rate),
        target: target
    };

    try {

        const response = await fetch(
            "https://cricket-strategy-engine.onrender.com/api/v1/predict",
            {
                method: "POST",
                headers: {
                    "Content-Type": "application/json"
                },
                body: JSON.stringify(payload)
            }
        );

        if (!response.ok) {
            throw new Error("Server error");
        }

        const data = await response.json();

        const probability = parseFloat(data.win_probability);

        const resultColor =
            data.match_result === "Win" ? "#00c853" : "#ff1744";

        resultDiv.innerHTML = `
            <h2 style="color:${resultColor};">
                Prediction: ${data.match_result}
            </h2>

            <p><b>Win Probability:</b> ${probability}%</p>

            <div style="
                background:#e0e0e0;
                border-radius:10px;
                overflow:hidden;
                margin-bottom:20px;
            ">
                <div style="
                    width:${probability}%;
                    background:${resultColor};
                    color:white;
                    padding:8px;
                    text-align:center;
                    font-weight:bold;
                ">
                    ${probability}%
                </div>
            </div>

            <h3>📊 Match Situation</h3>

            <p><b>Runs Remaining:</b> ${runsRemaining}</p>

            <p><b>Balls Remaining:</b> ${ballsRemaining}</p>

            <p><b>Required Run Rate:</b> ${requiredRunRate}</p>
        `;

        // Generate graph
        generateGraph(probability);

        // Generate strategy
        generateStrategy(requiredRunRate, wickets, ballsRemaining);

    } catch (error) {

        resultDiv.innerHTML = `
            <p style="color:red;">
                ❌ Error connecting to prediction server.
            </p>
        `;

        console.error(error);
    }
}



function generateGraph(probability) {

    const ctx = document.getElementById("probabilityChart");

    if (chart) {
        chart.destroy();
    }

    chart = new Chart(ctx, {

        type: "line",

        data: {

            labels: ["Start", "Mid Innings", "Current"],

            datasets: [
                {
                    label: "Win Probability",
                    data: [50, probability / 2, probability],
                    tension: 0.3,
                    fill: false
                }
            ]
        },

        options: {
            responsive: true
        }

    });

}



function generateStrategy(rrr, wickets, ballsRemaining) {

    const strategyBox = document.getElementById("strategyBox");

    let message = "";

    if (rrr < 7) {
        message =
            "🟢 Comfortable chase. Focus on strike rotation and avoid risky shots.";
    }

    else if (rrr >= 7 && rrr <= 9) {
        message =
            "🟡 Balanced chase. Target at least one boundary every over.";
    }

    else if (rrr > 9 && wickets <= 6) {
        message =
            "🔴 High pressure situation. Aggressive batting required.";
    }

    else if (rrr > 10 && wickets > 6) {
        message =
            "⚠ Critical situation. Take calculated risks and attack weak bowlers.";
    }

    else {
        message =
            "🧠 Smart play needed. Build partnerships and keep scoreboard moving.";
    }

    strategyBox.innerHTML = `
        <h3>🤖 AI Strategy Suggestion</h3>
        <p>${message}</p>
        <p><b>Balls Remaining:</b> ${ballsRemaining}</p>
    `;
}