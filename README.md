# Cosa Inutile

Integrazione personalizzata minimale per **Home Assistant** (compatibile con **HACS**) che aggiunge un agente conversazionale per **Assist** basato su **Google Gemini** (`google-genai`).

## Perché questa integrazione?

A differenza dell'integrazione ufficiale, **Cosa Inutile** invia a Gemini **solo il prompt di sistema e il messaggio dell'utente**, senza allegare automaticamente la lista delle entità di Home Assistant. In questo modo:

- riduce al minimo il consumo di token;
- aiuta a prevenire errori di rate limit (`429`).

## Installazione tramite HACS

1. Apri **HACS** in Home Assistant.
2. Vai su **Integrazioni** → menu in alto a destra (⋮) → **Repository personalizzati**.
3. Aggiungi `https://github.com/vitoma1989/cosa-inutile` selezionando la categoria **Integrazione**.
4. Cerca **Cosa Inutile**, installala e riavvia Home Assistant.

## Configurazione

1. Vai su **Impostazioni → Dispositivi e servizi → Aggiungi integrazione**.
2. Cerca **Cosa Inutile**.
3. Inserisci:
   - **Chiave API Gemini** (generabile da Google AI Studio);
   - **Modello Gemini** (predefinito: `gemini-2.5-flash`, oppure un altro modello a scelta);
   - **Prompt di sistema** personalizzato.
4. Vai su **Impostazioni → Assistenti vocali** e seleziona **Cosa Inutile** come agente di conversazione.

Puoi modificare modello e prompt di sistema in qualsiasi momento cliccando su **Configura** nella scheda dell'integrazione.
