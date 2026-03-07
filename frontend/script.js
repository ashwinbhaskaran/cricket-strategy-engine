async function predictMatch() {

    const overs = parseFloat(document.getElementById("overs").value);
    const runs = parseInt(document.getElementById("runs").value);
    const wickets = parseInt(document.getElementById("wickets").value);
    const target = parseInt(document.getElementById("target").value);

    const resultDiv = document.getElementById("result");

    // Input validation
    if (isNaN(overs) || isNaN(runs) || isNaN(wickets) || isNaN(target)) {
        resultDiv.innerHTML = "⚠ Please fill all fields.";
        return;
    }

    if (overs === 0) {
        resultDiv.innerHTML = "⚠ Overs cannot be 0.";
        return;
    }

    resultDiv.innerHTML = "⏳ Predicting...";

    // Auto-calculate run rate
    const run_rate = (runs / overs).toFixed(2);

    // Match calculations
    const ballsRemaining = Math.floor((20 - overs) * 6);
    const runsRemaining = target - runs;
    const requiredRunRate = ((runsRemaining) / (ballsRemaining / 6)).toFixed(2);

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

        const data = await response.json();

        const probability = parseFloat(data.win_probability);

        // Dynamic color for result
        const resultColor = data.match_result === "Win" ? "#00c853" : "#ff1744";

        resultDiv.innerHTML = `
        <h2 style="color:${resultColor};">Prediction: ${data.match_result}</h2>

        <p><b>Win Probability:</b> ${data.win_probability}</p>

        <div style="background:#ddd;border-radius:10px;margin-bottom:15px;">
            <div style="
                width:${probability}%;
                background:${resultColor};
                color:white;
                padding:6px;
                border-radius:10px;
                text-align:center;
            ">
                ${probability}%
            </div>
        </div>

        <h3>Match Situation</h3>
        <p>Runs Remaining: ${runsRemaining}</p>
        <p>Balls Remaining: ${ballsRemaining}</p>
        <p>Required Run Rate: ${requiredRunRate}</p>
        `;

    } catch (error) {

        resultDiv.innerHTML = "❌ Error connecting to server.";

    }
}