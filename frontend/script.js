let user1Answers = [];
let user2Answers = [];

function nextStep(currentStepId, nextStepId) {
    if (currentStepId === 'user1') {
        user1Answers = [
            parseInt(document.getElementById('u1-q1').value),
            parseInt(document.getElementById('u1-q2').value),
            parseInt(document.getElementById('u1-q3').value),
            parseInt(document.getElementById('u1-q4').value),
            parseInt(document.getElementById('u1-q5').value)
        ];
    }
    if (currentStepId === 'user2') {
        user2Answers = [
            parseInt(document.getElementById('u2-q1').value),
            parseInt(document.getElementById('u2-q2').value),
            parseInt(document.getElementById('u2-q3').value),
            parseInt(document.getElementById('u2-q4').value),
            parseInt(document.getElementById('u2-q5').value)
        ];
    }

    document.getElementById(`step-${currentStepId}`).classList.remove('active');
    setTimeout(() => {
        document.getElementById(`step-${nextStepId}`).classList.add('active');
    }, 500);
}

async function startAnalysis() {
    // Collect user 2 answers
    nextStep('user2', 'loading');
    
    const statusEl = document.getElementById('loading-status');
    
    // Simulate complex Big Data process logs
    setTimeout(() => statusEl.innerText = "Vectorizing Traits...", 1000);
    setTimeout(() => statusEl.innerText = "Applying LSH Algorithms...", 2000);
    setTimeout(() => statusEl.innerText = "Computing Euclidean Distance...", 3000);

    // Call API while animating
    try {
        const response = await fetch('http://localhost:8000/api/compatibility', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            },
            body: JSON.stringify({
                user1_answers: user1Answers,
                user2_answers: user2Answers
            })
        });
        
        const data = await response.json();
        
        setTimeout(() => {
            showResults(data.compatibility_score, data.big_data_insights);
        }, 4000); // ensuring the loader shows for at least 4 seconds for suspense
    } catch (error) {
        console.error("API Error:", error);
        // Fallback for demo without backend
        setTimeout(() => {
            showResults(Math.floor(Math.random() * 50) + 50, "Backend Not Reachable - Mock Data");
        }, 4000);
    }
}

function showResults(score, insights) {
    document.getElementById('step-loading').classList.remove('active');
    const resultStep = document.getElementById('step-results');
    resultStep.classList.add('active');

    // Animate SVG Meter
    const circle = document.getElementById('score-circle');
    const text = document.getElementById('score-text');
    const quirkyMsg = document.getElementById('quirky-msg');
    
    // SVG stroke-dasharray max is 100
    circle.style.strokeDasharray = `${score}, 100`;
    
    if (score > 80) {
        circle.style.stroke = "#4CAF50"; // Green for great match
        quirkyMsg.innerText = "Soulmates! Spark's LSH found a perfect cluster!";
        fireConfetti();
    } else if (score > 50) {
        circle.style.stroke = "#FFC107"; // Yellow for decent
        quirkyMsg.innerText = "Not bad! You're in the same Big Data neighborhood.";
        fireConfetti();
    } else {
        circle.style.stroke = "#F44336"; // Red for poor
        quirkyMsg.innerText = "Oof... the Euclidean Distance between you is vast.";
    }

    // Roll numbers up
    let current = 0;
    const interval = setInterval(() => {
        if (current >= score) {
            clearInterval(interval);
            text.textContent = `${score}%`;
        } else {
            current++;
            text.textContent = `${current}%`;
        }
    }, 20);

    document.getElementById('stats-detail').innerText = insights;
}

function fireConfetti() {
    var count = 200;
    var defaults = {
        origin: { y: 0.7 },
        zIndex: 1000
    };

    function fire(particleRatio, opts) {
        confetti(Object.assign({}, defaults, opts, {
            particleCount: Math.floor(count * particleRatio)
        }));
    }

    fire(0.25, { spread: 26, startVelocity: 55 });
    fire(0.2, { spread: 60 });
    fire(0.35, { spread: 100, decay: 0.91, scalar: 0.8 });
    fire(0.1, { spread: 120, startVelocity: 25, decay: 0.92, scalar: 1.2 });
    fire(0.1, { spread: 120, startVelocity: 45 });
}

function resetApp() {
    document.getElementById('step-results').classList.remove('active');
    setTimeout(() => {
        document.getElementById('step-welcome').classList.add('active');
        document.getElementById('score-circle').style.strokeDasharray = "0, 100";
        document.getElementById('score-text').textContent = "0%";
    }, 500);
}
