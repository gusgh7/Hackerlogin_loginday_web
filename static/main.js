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

document.querySelectorAll(".pw-toggle").forEach(btn => {
    btn.addEventListener("click", () => {
        const input = document.getElementById(btn.dataset.target);
        if (!input) return;
        const showing = input.type === "text";
        input.type = showing ? "password" : "text";
        btn.classList.toggle("on", !showing);
        btn.setAttribute("aria-label", showing ? "비밀번호 표시" : "비밀번호 숨기기");
    });
});