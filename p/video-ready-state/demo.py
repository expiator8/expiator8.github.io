def ready(hd_seconds):
    start = 2
    audio = start + 3
    low = start + 6
    high = start + hd_seconds
    return max(audio, low) + 1, max(audio, high) + 1

print(ready(20))
print(ready(60))
