const contact = import.meta.env.VITE_PRIVACY_CONTACT

export function Privacy() {
  return <details className="privacy"><summary>Privacy</summary>
    <p>There is no account. A cookie that lasts one day links your analyses to this browser.</p>
    <ul>
      <li><strong>What is stored:</strong> the replays, teamsheets and questions you submit, which player you say you are, and the answers. Replays contain the player names shown in the battle.</li>
      <li><strong>Why:</strong> to run the analysis, show you its result and answer follow-up questions about the same replay.</li>
      <li><strong>Who receives it:</strong> the site runs on Google Cloud. Your question and the battle data, with the player names, go to the model provider you choose, Google Gemini or OpenAI. Replay links are read from Pokémon Showdown. Fonts load from Google Fonts.</li>
      <li><strong>For how long:</strong> you can open an analysis for one day. The stored files and records are then deleted automatically, normally within three days.</li>
      <li><strong>Your address:</strong> daily limits use a keyed code made from your IP address, kept for about two days. The hosting service also keeps ordinary access logs.</li>
      <li><strong>Delete it now:</strong> open Settings and choose “Reset and delete my data”. It removes the stored analyses and conversation of this browser. Data already sent to the model provider follows that provider's own policy.</li>
    </ul>
    {contact && <p>Questions or requests about your data: {contact}</p>}
  </details>
}
