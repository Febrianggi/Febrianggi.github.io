JUDUL: REA: Reverse Engineer Anything
TAHUN: 2026
RINGKASAN: Open-source toolkit for reverse engineering anything from app behavior down to native binaries.
KONTRIBUSI: Six merged changes: support for the index file of AI models split into several safetensors files, a fix that reports a ZIP file cut off partway as truncated instead of malformed, a follow-up that extends it to files saved by PyTorch, a regression test for truncated safetensors model files, a revision of the Indonesian README, and the same Indonesian terminology across the website.
TEKNIK: Safetensors and ZIP format parsing, regression testing, technical translation, documentation
TOOLS: TypeScript, Vitest
GAMBAR:
- assets/projects/rea-indonesian-readme/1.webp | REA website home page: the headline Reverse engineer anything. Reimagine everything., a short description of the toolkit, and the Get started button
- assets/projects/rea-indonesian-readme/2.webp | REA website in Indonesian, one of the editions whose wording I aligned with the README
- assets/projects/rea-indonesian-readme/3.webp | REA case studies page: how an authenticator app makes its login codes, and how a CTF flag checker is solved
LINK_REPO: https://github.com/morluto/rea
PR_AUTHOR: Febrianggi
LINK_DEMO: https://rea.tools/
LABEL_DEMO: Open website
METODE: The Indonesian README was compared line by line with the English source. Stiff literal translations were rewritten into natural Indonesian, and technical terms were kept in the form Indonesian readers actually use, such as game, slider, prompt and OTP.

A shared synthetic safetensors file now covers two failure cases in the target failure conformance tests: a header that is cut off and tensor data that is cut off. Each case checks that the command line and the MCP tools report the same failure.

The Indonesian website catalog was then brought in line with the README, so the same concept carries the same name on every page, for example OTP code, flag checker and reconstructed code.

A ZIP file left incomplete by an interrupted download was reported as malformed whenever the cut came after its first header. When the end record is missing, REA now follows the entries the file declares. If the file ends inside one of them, REA reports it as truncated, with the position, the bytes available and the bytes required.

That fix relies on each entry's size being stored before its data. PyTorch's torch.save stores the size after the data, so real checkpoints were still reported as malformed. The follow-up looks for the size record behind the data instead, and reports the file as truncated when the file ends before that record.

Large models on Hugging Face are split into several safetensors files, and a small index file records which file holds each tensor. REA used to refuse that index as unrecognized. It now lists the file declared for each tensor, the number of tensors per file and the declared totals, without opening the model files themselves.
HASIL:
- The revised Indonesian README was merged into the main branch of the project (#19492).
- The safetensors regression test was merged (#22665); the conformance suite went from 136 to 137 passing cases.
- 75 messages in the Indonesian website edition were updated to the README terminology and merged (#22755).
- The ZIP fix was merged (#23265). When a 1,011-byte test archive was cut at every possible length, malformed results fell from 982 to 7.
- The PyTorch follow-up was merged (#23477). When a 4,937-byte checkpoint from torch.save was cut at every possible length, malformed results fell from 4,907 to 10.
- Support for the safetensors index file was merged (#24169). For a small GPT-2 model saved in 5 files, all 40 reported tensor locations matched the files.
