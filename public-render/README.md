# glow-render

Free render farm for Glow Films' 3D cartoons. One press of **Actions > Render a film > Run workflow**
renders a whole film on free public GitHub runners, many parts at once.

- This repo is public on purpose: it holds only the build code of films that are ready to render.
- No keys or secrets live here. Every rendered part is encrypted on the runner with `render-key.txt`
  (a public key) before it is saved, so nobody can watch a film before it is released. Only the
  private production repo holds the matching key and assembles the film.
- Branches named `out/<film>/pNN` hold the encrypted parts; they are replaced by the next render.

The films and characters are © Glow Films. The code is shared for reading; it is not offered for reuse.
