# Queues for the two buttons

The buttons need no typing. With their box left empty they take the first line of a queue:

- `kaggle-render.txt`: Start Kaggle render. Each line is a folder under `kaggle/` and its parts. The line comes off the queue once its render has started.
- `youtube-upload.txt`: Upload to YouTube. Each line is the name of `uploads/<name>.yml`. A film goes on this queue only after it has passed Gemini and been okayed, and comes off once its upload has gone through.

Typing a name in the box still works and leaves the queue alone.
