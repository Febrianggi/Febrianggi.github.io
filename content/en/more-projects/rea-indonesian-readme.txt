JUDUL: REA: Reverse Engineer Anything
TAHUN: 2026
RINGKASAN: Open-source toolkit for reverse engineering anything from app behavior down to native binaries.
KONTRIBUSI: Three merged changes: a revision of the Indonesian README, a regression test for truncated safetensors model files, and the same Indonesian terminology across the website.
TEKNIK: Technical translation, documentation, regression testing
TOOLS: TypeScript, Vitest
GAMBAR:
- assets/projects/rea-indonesian-readme/1.webp | REA website home page: the headline Reverse engineer anything. Reimagine everything., a short description of the toolkit, and the Get started button
LINK_REPO: https://github.com/morluto/rea
PR_AUTHOR: Febrianggi
LINK_DEMO: https://rea.tools/
LABEL_DEMO: Open website
METODE: The Indonesian README was compared line by line with the English source. Stiff literal translations were rewritten into natural Indonesian, and technical terms were kept in the form Indonesian readers actually use, such as game, slider, prompt and OTP.

A shared synthetic safetensors file now covers two failure cases in the target failure conformance tests: a header that is cut off and tensor data that is cut off. Each case checks that the command line and the MCP tools report the same failure.

The Indonesian website catalog was then brought in line with the README, so the same concept carries the same name on every page, for example OTP code, flag checker and reconstructed code.
HASIL:
- The revised Indonesian README was merged into the main branch of the project (#19492).
- The safetensors regression test was merged (#22665); the conformance suite went from 136 to 137 passing cases.
- 75 messages in the Indonesian website edition were updated to the README terminology and merged (#22755).
