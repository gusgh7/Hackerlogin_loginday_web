document.querySelectorAll(".flash-msg").forEach(el => {
    alert(el.textContent);
});

const timerEl = document.getElementById("otp-timer");

if (timerEl) {
    let remaining = parseInt(timerEl.dataset.remaining, 10) || 0;

    const render = () => {
        if (remaining <= 0) {
            timerEl.textContent = "만료됨";
            timerEl.classList.add("expired");
            return true;
        }
        const m = Math.floor(remaining / 60);
        const s = String(remaining % 60).padStart(2, "0");
        timerEl.textContent = `${m}:${s}`;
        return false;
    };

    if (!render()) {
        const id = setInterval(() => {
            remaining -= 1;
            if (render()) clearInterval(id);
        }, 1000);
    }
}
