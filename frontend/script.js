async function predictMatch() {

    const overs = parseFloat(document.getElementById("overs").value);
    const runs = parseInt(document.getElementById("runs").value);
    const wickets = parseInt(document.getElementById("wickets").value);
    const run_rate = parseFloat(document.getElementById("run_rate").value);
    const target = parseInt(document.getElementById("target").value);

    const resultDiv = document.getElementById("result");

    const payload = {
        overs: overs,
        runs: runs,
        wickets: wickets,
        run_rate: run_rate,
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

        resultDiv.innerHTML = `
            <p><strong>Result:</strong> ${data.match_result}</p>
            <p><strong>Win Probability:</strong> ${data.win_probability}</p>
        `;

    } catch (error) {
        resultDiv.innerHTML = "Error connecting to server.";
    }
}