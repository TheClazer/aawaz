# Demo video (under 3 minutes)

Before recording: run `run.bat`, open http://localhost:8000, and reset the network so the counts start at zero:
`curl -X POST http://localhost:8000/api/demo/reset` (or restart with a fresh `backend/aawaz.db`).
Use Chrome. Turn the speaker on so the spoken advice is audible. Two people: **A** speaks Hindi, **B** speaks English or Kannada.

| Time | On screen | What's said |
|---|---|---|
| 0:00–0:15 | A phone on a table, ringing. Cut to the AAWAZ home screen. | Voice-over: "Scam calls don't hack your phone. They follow a script. And the script has a gap: 'I'll call you back in ten minutes.'" |
| 0:15–0:55 | **User A** taps the mic and speaks in Hindi: *"Ek call aaya, bola FedEx courier se hai, mere naam ke parcel mein drugs mile hain. Police aayegi, giraftar karenge. Phir call senior officer ko transfer kiya. Bola kisi ko mat batana, phone mat kaatna. Bola das minute mein dobara call karenge."* | The steps light up one by one, ending on "You are here: step 5 of 8". The "Likely next" step glows: *video call*. AAWAZ **speaks** the warning in Hindi. |
| 0:55–1:05 | A taps **Share the pattern**. | Voice-over: "Only the steps are shared. Not her words, not her number." |
| 1:05–1:20 | Play an audio clip of the "callback": *"Madam, please join this Skype video call and keep your camera on."* | Voice-over: "Exactly what AAWAZ said would come next." This is the key moment. |
| 1:20–2:00 | **New conversation.** **User B** speaks in English (or Kannada): *"A man said he's from customs, a parcel in my name had illegal passports, a case is registered. He told me not to tell anyone and stay on the line. Then he asked me to install AnyDesk."* | AAWAZ matches the same script and says "Someone reported the same script in Hindi earlier today." The yellow box shows *"Asks you to install an app"*, which isn't in the script yet. B taps **Share**, and the script now includes it, marked "Added from a report". |
| 2:00–2:40 | B taps **Help me report this** and answers by voice: "today at 4 pm", the number, "yes", "48 thousand", "PhonePe", "skip". | The report fills in, is read back, and shows **Call 1930** and **Copy report**. |
| 2:40–3:00 | The "Scripts AAWAZ knows" screen, showing the new step. | "Different language, different caller, same script. One person's report warns the next person before the scammer gets to that step." |

Backup: if the microphone fails while recording, use the **Or try an example** buttons. They run the same pipeline on the same sentences.
