document.addEventListener("DOMContentLoaded", () => {
    const startScreen = document.getElementById("start-screen");
    const activeScreen = document.getElementById("active-screen");
    const btnWake = document.getElementById("btn-wake");
    const btnListen = document.getElementById("btn-listen");
    const status = document.getElementById("status");
    const chatContainer = document.querySelector(".chat-container");
    const waveform = document.getElementById("waveform");

    let currentAudio = null;

    // Speech Recognition Setup
    const SpeechRecognition = window.SpeechRecognition || window.webkitSpeechRecognition;
    let recognition = null;
    
    if (SpeechRecognition) {
        recognition = new SpeechRecognition();
        recognition.continuous = false;
        recognition.lang = 'en-US';
        recognition.interimResults = false;
        recognition.maxAlternatives = 1;
    }

    function addMessage(text, sender) {
        const msgDiv = document.createElement("div");
        msgDiv.className = `message ${sender}`;
        msgDiv.textContent = text;
        chatContainer.appendChild(msgDiv);
        chatContainer.scrollTop = chatContainer.scrollHeight;
    }

    // Play high quality audio from server
    function playAudio(url) {
        if (currentAudio) {
            currentAudio.pause();
            currentAudio.currentTime = 0;
        }
        
        currentAudio = new Audio(url);
        waveform.classList.add("active", "speaking");
        
        currentAudio.play().catch(e => {
            console.error("Error playing audio:", e);
            waveform.classList.remove("active", "speaking");
        });
        
        currentAudio.onended = () => {
            waveform.classList.remove("active", "speaking");
            currentAudio = null;
        };
    }

    // Preload Greeting
    let preloadedGreetingUrl = null;
    const hour = new Date().getHours();
    let timeGreeting = "Good evening";
    if (hour < 12) timeGreeting = "Good morning";
    else if (hour < 18) timeGreeting = "Good afternoon";
    const fullGreeting = `${timeGreeting}! I am Nova. How can I help you today?`;

    fetch("/synthesize", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ text: fullGreeting })
    }).then(res => res.json()).then(data => {
        if(data.audio_url) {
            preloadedGreetingUrl = data.audio_url;
            // Force browser to fetch the file into cache
            new Audio(data.audio_url).load(); 
        }
    });

    // Wake Up Button
    btnWake.addEventListener("click", () => {
        startScreen.classList.remove("active");
        activeScreen.classList.add("active");
        
        addMessage(fullGreeting, "assistant");
        
        // Play instantly from preloaded url
        if (preloadedGreetingUrl) {
            playAudio(preloadedGreetingUrl);
        } else {
            // Fallback if not loaded in time
            fetch("/synthesize", {
                method: "POST",
                headers: { "Content-Type": "application/json" },
                body: JSON.stringify({ text: fullGreeting })
            }).then(res => res.json()).then(data => {
                if(data.audio_url) playAudio(data.audio_url);
            });
        }
    });

    // Listen Button
    if (recognition) {
        btnListen.addEventListener("click", () => {
            // Instantly stop any talking if the user clicks Listen
            if (currentAudio) {
                currentAudio.pause();
                currentAudio.currentTime = 0;
                currentAudio = null;
                waveform.classList.remove("speaking");
            }

            recognition.start();
            status.textContent = "Listening...";
            btnListen.disabled = true;
            waveform.classList.add("active", "listening");
        });

        recognition.onresult = async (event) => {
            const transcript = event.results[0][0].transcript;
            status.textContent = "Thinking...";
            waveform.classList.remove("listening");
            
            addMessage(transcript, "user");
            
            try {
                const response = await fetch("/process", {
                    method: "POST",
                    headers: { "Content-Type": "application/json" },
                    body: JSON.stringify({ text: transcript })
                });
                
                const data = await response.json();
                addMessage(data.response, "assistant");
                
                if(data.audio_url) {
                    playAudio(data.audio_url);
                }
                
                if(data.action === "open_url" && data.url) {
                    // Open the URL in a new tab
                    window.open(data.url, "_blank");
                }
                
            } catch (error) {
                console.error("Error:", error);
                addMessage("Connection error.", "assistant");
            }
            
            status.textContent = "Ready";
            btnListen.disabled = false;
        };

        recognition.onspeechend = () => {
            recognition.stop();
        };

        recognition.onerror = (event) => {
            status.textContent = `Error: ${event.error}`;
            waveform.classList.remove("listening", "active");
            btnListen.disabled = false;
        };
    }
});
