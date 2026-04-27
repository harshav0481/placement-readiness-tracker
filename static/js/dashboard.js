(function () {
  "use strict";

  document.addEventListener("DOMContentLoaded", function () {
    var root = document.getElementById("dashboard-data");
    if (!root || typeof Chart === "undefined") return;

    function parse(key) {
      return parseFloat(root.getAttribute("data-" + key) || "0") || 0;
    }

    var readiness = parse("readiness");
    var dsa = parse("dsa");
    var resume = parse("resume");
    var projects = parse("projects");
    var mock = parse("mock");
    var softskills = parse("softskills");

    // Radar: DSA, Resume, Projects, Mock, Soft Skills
    var radarCtx = document.getElementById("dsaRadarChart");
    if (radarCtx) {
      new Chart(radarCtx, {
        type: "radar",
        data: {
          labels: ["DSA", "Resume", "Projects", "Mock", "Soft Skills"],
          datasets: [
            {
              label: "Score",
              data: [dsa, resume, projects, mock, softskills],
              backgroundColor: "rgba(37, 99, 235, 0.2)",
              borderColor: "rgba(37, 99, 235, 1)",
              pointBackgroundColor: "rgba(37, 99, 235, 1)",
            },
          ],
        },
        options: {
          responsive: true,
          scales: {
            r: {
              suggestedMin: 0,
              suggestedMax: 100,
            },
          },
          plugins: {
            legend: { display: false },
          },
        },
      });
    }

    // Pie: same 5 components
    var pieCtx = document.getElementById("readinessPieChart");
    if (pieCtx) {
      new Chart(pieCtx, {
        type: "pie",
        data: {
          labels: ["DSA", "Resume", "Projects", "Mock", "Soft Skills"],
          datasets: [
            {
              data: [dsa, resume, projects, mock, softskills],
              backgroundColor: [
                "#3b82f6",
                "#22c55e",
                "#f97316",
                "#a855f7",
                "#0ea5e9",
              ],
            },
          ],
        },
        options: {
          responsive: true,
          plugins: {
            legend: { position: "bottom" },
          },
        },
      });
    }

    // Optional: animate readiness ring
    var ring = document.querySelector(".ring-circle");
    if (ring && readiness > 0) {
      var target = readiness;
      var current = 0;
      function step() {
        current += (target - current) * 0.12;
        if (Math.abs(target - current) < 0.5) {
          ring.style.setProperty("--readiness", String(target));
        } else {
          ring.style.setProperty("--readiness", String(current));
          requestAnimationFrame(step);
        }
      }
      requestAnimationFrame(step);
    }
  });
})();
