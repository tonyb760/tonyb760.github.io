(() => {
  const roles = [
    "RED TEAM OPERATOR",
    "OFFENSIVE SECURITY ENGINEER",
    "AI SECURITY BUILDER"
  ];

  const roleText = document.getElementById("role-text");
  let roleIndex = 0;
  let charIndex = roles[0].length;
  let deleting = true;

  const motionPreference = window.matchMedia("(prefers-reduced-motion: reduce)");
  let roleTimer;

  function typeRole() {
    if (!roleText || motionPreference.matches) return;
    const role = roles[roleIndex];

    if (deleting) {
      charIndex -= 1;
      roleText.textContent = role.slice(0, charIndex);
      if (charIndex <= 0) {
        deleting = false;
        roleIndex = (roleIndex + 1) % roles.length;
        roleTimer = setTimeout(typeRole, 280);
        return;
      }
      roleTimer = setTimeout(typeRole, 28);
      return;
    }

    const nextRole = roles[roleIndex];
    charIndex += 1;
    roleText.textContent = nextRole.slice(0, charIndex);

    if (charIndex >= nextRole.length) {
      deleting = true;
      roleTimer = setTimeout(typeRole, 1800);
      return;
    }

    roleTimer = setTimeout(typeRole, 54);
  }

  if (roleText && !motionPreference.matches) roleTimer = setTimeout(typeRole, 1600);
  motionPreference.addEventListener("change", () => {
    clearTimeout(roleTimer);
    roleIndex = 0;
    charIndex = roles[0].length;
    deleting = true;
    if (roleText) roleText.textContent = roles[0];
    if (!motionPreference.matches) roleTimer = setTimeout(typeRole, 1600);
  });

  const menuButton = document.querySelector(".menu-button");
  const menuButtonLabel = document.getElementById("menu-button-label");
  const mobileNav = document.getElementById("mobile-nav");

  function closeMenu() {
    menuButton?.setAttribute("aria-expanded", "false");
    if (menuButtonLabel) menuButtonLabel.textContent = "Open menu";
    mobileNav?.classList.remove("is-open");
    document.body.classList.remove("menu-open");
  }

  menuButton?.addEventListener("click", () => {
    const expanded = menuButton.getAttribute("aria-expanded") === "true";
    menuButton.setAttribute("aria-expanded", String(!expanded));
    if (menuButtonLabel) menuButtonLabel.textContent = expanded ? "Open menu" : "Close menu";
    mobileNav.classList.toggle("is-open", !expanded);
    document.body.classList.toggle("menu-open", !expanded);
  });

  mobileNav?.querySelectorAll("a").forEach((link) => {
    link.addEventListener("click", closeMenu);
  });

  window.matchMedia("(min-width: 961px)").addEventListener("change", (event) => {
    if (event.matches) closeMenu();
  });

  const backToTop = document.getElementById("back-to-top");

  backToTop?.addEventListener("click", (event) => {
    event.preventDefault();
    const reducedMotion = window.matchMedia("(prefers-reduced-motion: reduce)").matches;
    window.scrollTo({ top: 0, left: 0, behavior: reducedMotion ? "auto" : "smooth" });
  });

  const revealItems = document.querySelectorAll("[data-reveal]");
  if ("IntersectionObserver" in window && !window.matchMedia("(prefers-reduced-motion: reduce)").matches) {
    const revealObserver = new IntersectionObserver((entries, observer) => {
      entries.forEach((entry) => {
        if (!entry.isIntersecting) return;
        entry.target.classList.add("is-visible");
        observer.unobserve(entry.target);
      });
    }, { threshold: 0.12 });

    revealItems.forEach((item) => {
      item.classList.add("reveal-pending");
      revealObserver.observe(item);
    });
  } else {
    revealItems.forEach((item) => item.classList.add("is-visible"));
  }

  const tabs = [...document.querySelectorAll(".surface-tab")];
  const panels = document.querySelectorAll(".surface-panel");

  function activateTab(tab, moveFocus = false) {
    const targetId = tab.dataset.panel;

    tabs.forEach((candidate) => {
      const active = candidate === tab;
      candidate.classList.toggle("is-active", active);
      candidate.setAttribute("aria-selected", String(active));
      candidate.tabIndex = active ? 0 : -1;
    });

    panels.forEach((panel) => {
      const active = panel.id === targetId;
      panel.hidden = !active;
      panel.classList.toggle("is-active", active);
    });

    if (moveFocus) tab.focus();
  }

  tabs.forEach((tab, index) => {
    tab.addEventListener("click", () => activateTab(tab));
    tab.addEventListener("keydown", (event) => {
      let nextIndex;

      if (event.key === "ArrowRight") nextIndex = (index + 1) % tabs.length;
      if (event.key === "ArrowLeft") nextIndex = (index - 1 + tabs.length) % tabs.length;
      if (event.key === "Home") nextIndex = 0;
      if (event.key === "End") nextIndex = tabs.length - 1;
      if (nextIndex === undefined) return;

      event.preventDefault();
      activateTab(tabs[nextIndex], true);
    });
  });

  const methodSteps = {
    "scope": {
        "coreTitle": "SCOPE",
        "coreNote": "AGREE THE BOUNDARIES",
        "prompt": "What are we authorised to test?",
        "inputTitle": "OBJECTIVES & CONSTRAINTS",
        "inputCopy": "Business objectives, in-scope assets, access conditions and operational constraints.",
        "decisionTitle": "AGREE THE RULES OF ENGAGEMENT",
        "decisionCopy": "Define permitted actions, escalation contacts, stop conditions and evidence-handling requirements.",
        "outputTitle": "AGREED ASSESSMENT SCOPE",
        "outputCopy": "A clear scope and test plan that connect authorised activity to the engagement objectives.",
        "index": "DECISION / 01"
    },
    "threat": {
        "coreTitle": "THREAT MODEL",
        "coreNote": "OBJECTIVES GUIDE THE TEST",
        "prompt": "Which threats matter to this environment?",
        "inputTitle": "ENVIRONMENT & OBJECTIVES",
        "inputCopy": "Critical assets, identity dependencies, business workflows and relevant threat scenarios.",
        "decisionTitle": "SELECT RELEVANT SCENARIOS",
        "decisionCopy": "Choose plausible starting conditions and attacker objectives that fit the authorised scope.",
        "outputTitle": "THREAT-INFORMED TEST PLAN",
        "outputCopy": "Prioritised scenarios with explicit assumptions, target outcomes and coverage limits.",
        "index": "DECISION / 02"
    },
    "observe": {
        "index": "DECISION / 03",
        "coreTitle": "OBSERVE",
        "coreNote": "SIGNAL BEFORE HYPOTHESIS",
        "prompt": "What did the environment expose?",
        "inputTitle": "RAW SIGNALS",
        "inputCopy": "Responses, routes, identities, service behaviour and environmental context.",
        "decisionTitle": "SEPARATE SIGNAL FROM NOISE",
        "decisionCopy": "Determine what is real, relevant and worth carrying into the working model.",
        "outputTitle": "VERIFIED OBSERVATIONS",
        "outputCopy": "Timestamped observations with scope, source and enough context to reproduce them."
    },
    "model": {
        "index": "DECISION / 04",
        "coreTitle": "PATH MODEL",
        "coreNote": "CONTEXT CREATES MEANING",
        "prompt": "Why did that evidence matter?",
        "inputTitle": "VERIFIED CONTEXT",
        "inputCopy": "Confirmed observations, dependencies, identities and known environmental constraints.",
        "decisionTitle": "MAP TRUST AND DEPENDENCIES",
        "decisionCopy": "Connect the evidence to boundaries, assumptions and plausible paths through the system.",
        "outputTitle": "RANKED HYPOTHESES",
        "outputCopy": "A system model with candidate paths ordered by relevance, impact and confidence."
    },
    "validate": {
        "index": "DECISION / 05",
        "coreTitle": "VALIDATE",
        "coreNote": "PROOF OVER ASSUMPTION",
        "prompt": "Which hypothesis survived validation?",
        "inputTitle": "RANKED HYPOTHESES",
        "inputCopy": "Candidate paths with their assumptions, expected signals and confidence levels.",
        "decisionTitle": "TEST THE SMALLEST SAFE STEP",
        "decisionCopy": "Choose a controlled action that can confirm or refute the path without unnecessary exposure.",
        "outputTitle": "REPRODUCIBLE PROOF",
        "outputCopy": "Evidence tied directly to the hypothesis, including both positive and negative results."
    },
    "document": {
        "index": "DECISION / 06",
        "coreTitle": "EVIDENCE",
        "coreNote": "PRESERVE THE CHAIN",
        "prompt": "What trust boundary failed?",
        "inputTitle": "VALIDATED EVIDENCE",
        "inputCopy": "Commands, responses, screenshots, system context and the limits of what was tested.",
        "decisionTitle": "PRESERVE PROVENANCE AND IMPACT",
        "decisionCopy": "Explain how each step connects, what it proves and where uncertainty remains.",
        "outputTitle": "TRACEABLE FINDING",
        "outputCopy": "A defensible record another operator or defender can understand and reproduce."
    },
    "detect": {
        "coreTitle": "DETECTION REVIEW",
        "coreNote": "COMPARE ACTIONS TO VISIBILITY",
        "prompt": "What could defenders see?",
        "inputTitle": "TEST TIMELINE & TELEMETRY",
        "inputCopy": "Validated test activity and the logs, alerts or monitoring data available within scope.",
        "decisionTitle": "CHECK VISIBILITY WITH DEFENDERS",
        "decisionCopy": "Compare expected signals to available evidence; distinguish observed gaps from untested detection opportunities.",
        "outputTitle": "DETECTION OBSERVATIONS",
        "outputCopy": "Documented visibility, coverage limits and recommendations tied to the tested activity.",
        "index": "DECISION / 07"
    },
    "remediate": {
        "coreTitle": "REMEDIATION",
        "coreNote": "BREAK THE ROOT CAUSE",
        "prompt": "Which control change breaks the chain?",
        "inputTitle": "FINDINGS & CONTROL FAILURES",
        "inputCopy": "Validated attack paths, affected assets, business impact and underlying configuration or design weaknesses.",
        "decisionTitle": "PRIORITISE EFFECTIVE CHANGES",
        "decisionCopy": "Recommend changes by root cause, blast radius and implementation value, in consultation with control owners.",
        "outputTitle": "ACTIONABLE REMEDIATION PLAN",
        "outputCopy": "Specific recommendations and validation criteria connected to the original evidence.",
        "index": "DECISION / 08"
    },
    "retest": {
        "coreTitle": "RETEST",
        "coreNote": "VALIDATE THE CHANGE",
        "prompt": "Does the original path still work?",
        "inputTitle": "IMPLEMENTED CHANGES & BASELINE",
        "inputCopy": "Remediation changes, the original reproduction conditions and authorised retest access.",
        "decisionTitle": "REPLAY & REVIEW RESIDUAL RISK",
        "decisionCopy": "Repeat relevant checks, compare application behaviour and record blocked, remaining or untested paths.",
        "outputTitle": "RETEST STATUS & RESIDUAL RISK",
        "outputCopy": "Evidence-based closure where demonstrated; otherwise an explicit remaining issue or validation limitation.",
        "index": "DECISION / 09"
    }
};

  const methodButtons = [...document.querySelectorAll("[data-method-step]")];
  const methodFields = {
    index: document.getElementById("method-index"),
    coreTitle: document.getElementById("method-core-title"),
    coreNote: document.getElementById("method-core-note"),
    prompt: document.getElementById("method-prompt"),
    inputTitle: document.getElementById("method-input-title"),
    inputCopy: document.getElementById("method-input-copy"),
    decisionTitle: document.getElementById("method-decision-title"),
    decisionCopy: document.getElementById("method-decision-copy"),
    outputTitle: document.getElementById("method-output-title"),
    outputCopy: document.getElementById("method-output-copy")
  };

  function activateMethod(button, moveFocus = false) {
    const step = methodSteps[button.dataset.methodStep];

    methodButtons.forEach((candidate) => {
      const active = candidate === button;
      candidate.classList.toggle("is-active", active);
      candidate.setAttribute("aria-pressed", String(active));
    });

    Object.entries(methodFields).forEach(([field, element]) => {
      if (element) element.textContent = step[field];
    });

    if (moveFocus) button.focus();
  }

  methodButtons.forEach((button, index) => {
    button.addEventListener("click", () => activateMethod(button));
    button.addEventListener("keydown", (event) => {
      let nextIndex;

      if (event.key === "ArrowRight" || event.key === "ArrowDown") nextIndex = (index + 1) % methodButtons.length;
      if (event.key === "ArrowLeft" || event.key === "ArrowUp") nextIndex = (index - 1 + methodButtons.length) % methodButtons.length;
      if (event.key === "Home") nextIndex = 0;
      if (event.key === "End") nextIndex = methodButtons.length - 1;
      if (nextIndex === undefined) return;

      event.preventDefault();
      activateMethod(methodButtons[nextIndex], true);
    });
  });

  const portraitFrame = document.getElementById("portrait-frame");
  const portraitStage = document.querySelector(".portrait-stage");

  if (
    portraitFrame &&
    portraitStage &&
    window.matchMedia("(pointer: fine)").matches &&
    !window.matchMedia("(prefers-reduced-motion: reduce)").matches
  ) {
    portraitStage.addEventListener("mousemove", (event) => {
      const rect = portraitStage.getBoundingClientRect();
      const x = (event.clientX - rect.left) / rect.width - 0.5;
      const y = (event.clientY - rect.top) / rect.height - 0.5;
      portraitFrame.style.transform = `rotateY(${x * 5}deg) rotateX(${y * -5}deg) translateZ(8px)`;
    });

    portraitStage.addEventListener("mouseleave", () => {
      portraitFrame.style.transform = "";
    });
  }

  const orchestrationLayer = document.querySelector(".arch-orchestration");

  orchestrationLayer?.addEventListener("click", () => {
    const disclosed = orchestrationLayer.classList.toggle("is-disclosed");
    orchestrationLayer.setAttribute("aria-expanded", String(disclosed));
  });

  const overlay = document.getElementById("terminal-overlay");
  const output = document.getElementById("terminal-output");
  const terminalForm = document.getElementById("terminal-form");
  const terminalInput = document.getElementById("terminal-input");
  const terminalClose = document.getElementById("terminal-close");
  const consoleLaunch = document.getElementById("console-launch");

  const commands = {
    help: [
      "AVAILABLE COMMANDS",
      "  whoami       operator profile",
      "  operations   current offensive focus",
      "  skills       capability map",
      "  methodology  decision loop",
      "  blackmagic   public R&D overview",
      "  projects | igris | research | credentials | publications | experience",
      "  fieldnotes   public research",
      "  github       open GitHub profile",
      "  contact      contact channels",
      "  clear        clear console",
      "  exit         close console"
    ].join("\n"),
    whoami: [
      "BHAVESH MANHAR",
      "",
      "ROLE           Red Team Operator",
      "FOCUS          Offensive Security / Identity / AI Security",
      "LOCATION       Nairobi, Kenya",
      "CALLSIGN       0xTonyb",
      "",
      "\"I document the path, not just the proof.\""
    ].join("\n"),
    operations: [
      "CURRENT FOCUS",
      "",
      "[+] Adversary simulation",
      "[+] Active Directory and hybrid identity attack paths",
      "[+] Web and API security",
      "[+] Mobile static and runtime testing",
      "[+] Operator-accountable AI security R&D"
    ].join("\n"),
    skills: [
      "CAPABILITY MAP",
      "",
      "IDENTITY       AD / Entra ID / ADCS / attack paths",
      "APPLICATION    Web / API / auth / mobile",
      "OPERATIONS     Recon / APT simulation / purple team",
      "AI SECURITY    MCP / RAG / agents / evaluation"
    ].join("\n"),
    methodology: [
      "ASSESSMENT LIFECYCLE",
      "",
      "SCOPE -> THREAT MODEL -> OBSERVE -> PATH MODEL",
      "VALIDATE -> EVIDENCE -> DETECTION REVIEW",
      "REMEDIATION -> RETEST",
      "",
      "Coverage depends on agreed scope and available evidence."
    ].join("\n"),
    blackmagic: [
      "PROJECT        BLACKMAGIC",
      "TYPE           PRIVATE SECURITY ENGINEERING R&D",
      "APPROACH       LOCAL-FIRST / AI-ASSISTED",
      "PRINCIPLE      OPERATOR ACCOUNTABILITY",
      "FOCUS          EVIDENCE / CONTINUITY / VALIDATION",
      "PUBLICATION    BM-E001 / ENGINEERING CASE STUDY",
      "REPOSITORY     PRIVATE",
      "",
      "DESIGN INTENT IS NOT A UNIVERSAL ENFORCEMENT GUARANTEE."
    ].join("\n"),
    fieldnotes: [
      "PUBLIC FIELD NOTES",
      "",
      "01  HTB Machines    Evidence-driven retired-machine notes",
      "02  WebVerse Pro    Public build and iteration workspace",
      "",
      "github.com/tonyb760"
    ].join("\n"),
    contact: [
      "CONTACT CHANNELS",
      "",
      "EMAIL      tonyb760@gmail.com",
      "LINKEDIN   linkedin.com/in/bhavesh-patel760/",
      "GITHUB     github.com/tonyb760"
    ].join("\n")
  };

  let previousFocus = null;
  const pageRegions = document.querySelectorAll("body > .skip-link, body > header, body > main, body > footer");

  function setPageInert(inert) {
    pageRegions.forEach((region) => {
      region.inert = inert;
    });
  }

  function openTerminal() {
    if (!overlay.hidden) return;
    previousFocus = document.activeElement;
    closeMenu();
    overlay.hidden = false;
    setPageInert(true);
    document.body.classList.add("terminal-open");
    requestAnimationFrame(() => terminalInput.focus());
  }

  function closeTerminal() {
    overlay.hidden = true;
    setPageInert(false);
    document.body.classList.remove("terminal-open");
    previousFocus?.focus?.();
  }

  function appendTerminal(text, className = "terminal-response") {
    const paragraph = document.createElement("p");
    paragraph.className = className;
    paragraph.textContent = text;
    output.appendChild(paragraph);
    output.scrollTop = output.scrollHeight;
  }

  function runCommand(rawCommand) {
    const command = rawCommand.trim().toLowerCase();
    if (!command) return;

    const commandLine = document.createElement("p");
    commandLine.className = "terminal-command";
    commandLine.innerHTML = `bhavesh@portfolio:~$ <strong></strong>`;
    commandLine.querySelector("strong").textContent = rawCommand;
    output.appendChild(commandLine);

    if (command === "clear") {
      output.innerHTML = "";
      return;
    }

    if (command === "exit") {
      closeTerminal();
      return;
    }

    if (command === "github") {
      appendTerminal("Opening GitHub profile...");
      window.open("https://github.com/tonyb760", "_blank", "noopener,noreferrer");
      return;
    }

    const destinations = {projects:"#engineering-projects",igris:"./igris.html",research:"./research.html",credentials:"#credentials",publications:"./research.html#published",experience:"./experience.html"};
    if (Object.hasOwn(destinations, command)) {
      closeTerminal();
      location.href = destinations[command];
      return;
    }
    if (commands[command]) {
      appendTerminal(
        commands[command],
        command === "blackmagic" ? "terminal-response terminal-redacted" : "terminal-response"
      );
    } else {
      appendTerminal(`command not found: ${command}\nType "help" for available commands.`, "terminal-dim");
    }

    output.scrollTop = output.scrollHeight;
  }

  terminalForm?.addEventListener("submit", (event) => {
    event.preventDefault();
    const value = terminalInput.value;
    terminalInput.value = "";
    runCommand(value);
  });

  terminalClose?.addEventListener("click", closeTerminal);
  consoleLaunch?.addEventListener("click", openTerminal);

  overlay?.addEventListener("click", (event) => {
    if (event.target === overlay) closeTerminal();
  });

  overlay?.addEventListener("keydown", (event) => {
    if (event.key !== "Tab") return;
    const focusable = [...overlay.querySelectorAll("button, input")].filter((element) => !element.disabled);
    const first = focusable[0];
    const last = focusable[focusable.length - 1];
    if (!first) return;
    if (event.shiftKey && document.activeElement === first) {
      event.preventDefault();
      last.focus();
    } else if (!event.shiftKey && document.activeElement === last) {
      event.preventDefault();
      first.focus();
    }
  });

  let easterEgg = "";
  const targetSequence = "blackmagic";

  window.addEventListener("keydown", (event) => {
    if (event.key === "Escape" && !overlay.hidden) {
      closeTerminal();
      return;
    }

    if (event.key === "Escape" && menuButton?.getAttribute("aria-expanded") === "true") {
      closeMenu();
      menuButton.focus();
      return;
    }

    if (event.ctrlKey && event.key === "`") {
      event.preventDefault();
      overlay.hidden ? openTerminal() : closeTerminal();
      return;
    }

    if (!overlay.hidden || event.target.closest?.("input, textarea, select, [contenteditable='true']")) return;

    if (event.key.length === 1 && /[a-z]/i.test(event.key)) {
      easterEgg = (easterEgg + event.key.toLowerCase()).slice(-targetSequence.length);
      if (easterEgg === targetSequence) {
        openTerminal();
        setTimeout(() => runCommand("blackmagic"), 180);
        easterEgg = "";
      }
    }
  });
})();
