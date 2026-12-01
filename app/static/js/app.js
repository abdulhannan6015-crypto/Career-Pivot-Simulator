document.addEventListener("DOMContentLoaded", () => {
  document.querySelectorAll(".roadmap-step").forEach(step => {
    const button = step.querySelector(".step-check");
    button.addEventListener("click", async () => {
      button.disabled = true;
      try {
        const response = await fetch(step.dataset.url, {method:"POST", headers:{"X-Requested-With":"XMLHttpRequest"}});
        if (!response.ok) throw new Error("Unable to update progress");
        const data = await response.json();
        step.classList.toggle("completed", !!data.completed);
        button.textContent = data.completed ? "✓" : String(Number(step.dataset.step) + 1);
        document.getElementById("progress-count").textContent = `${data.done}/${data.total}`;
        document.getElementById("progress-bar").style.width = `${data.percent}%`;
      } catch (error) { alert(error.message); }
      finally { button.disabled = false; }
    });
  });
});
