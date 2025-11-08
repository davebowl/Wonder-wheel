import time
import random
import sys
from rich.console import Console
from rich.progress import track
import pytchat
from googleapiclient.discovery import build
from tqdm import tqdm

console = Console()

# ====================================
# CONFIG - CHANGE THESE
# ====================================
YOUTUBE_VIDEO_URL = "https://www.youtube.com/watch?v=YOUR_VIDEO_ID"  # <-- PUT VIDEO URL HERE
USE_LIVE_CHAT = True        # Set False to force regular comments
SPIN_DURATION = 8           # seconds the wheel spins
MIN_MESSAGES = 50           # minimum names before allowing spin
# If using regular comments (not live):
DEVELOPER_KEY = "YOUR_YOUTUBE_API_KEY"  # get free at https://console.developers.google.com

# ====================================
# Extract video ID
# ====================================
def get_video_id(url):
    if "v=" in url:
        return url.split("v=")[1][:11]
    elif "youtu.be" in url:
        return url.split("/")[-1][:11]
    else:
        console.print("[red]Invalid YouTube URL![/red]")
        sys.exit()

video_id = get_video_id(YOUTUBE_VIDEO_URL)

# ====================================
# 1. Grab names from LIVE CHAT
# ====================================
def get_live_names():
    console.print(f"[cyan]Connecting to live chat for {video_id}...[/cyan]")
    chat = pytchat.create(video_id=video_id)
    if not chat.is_alive():
        console.print("[yellow]No live chat found. Falling back to video comments...[/yellow]")
        return get_comment_names()

    names = set()
    console.print("[green]Live chat active! Collecting names... (Ctrl+C to stop)[/green]")
    
    try:
        for _ in track(range(99999), description="Grabbing names..."):
            for c in chat.get().sync_items():
                name = c.author.name.strip()
                if name and len(name) < 30:  # filter bots/garbage
                    names.add(name)
                if len(names) % 50 == 0:
                    console.print(f"[bold]Collected {len(names)} unique names[/bold]")
            time.sleep(1)
    except KeyboardInterrupt:
        pass
    
    return list(names)

# ====================================
# 2. Fallback: Grab names from COMMENTS
# ====================================
def get_comment_names():
    console.print("[cyan]Fetching video comments...[/cyan]")
    youtube = build('youtube', 'v3', developerKey=DEVELOPER_KEY)
    
    names = set()
    request = youtube.commentThreads().list(
        part='snippet',
        videoId=video_id,
        maxResults=100,
        textFormat='plainText'
    )
    
    with tqdm(total=1000, desc="Comments") as pbar:
        while request and len(names) < 2000:
            response = request.execute()
            for item in response['items']:
                name = item['snippet']['topLevelComment']['snippet']['authorDisplayName']
                names.add(name.strip())
            request = youtube.commentThreads().list_next(request, response)
            pbar.update(len(response['items']))
            time.sleep(0.2)
    
    return list(names)

# ====================================
# 3. Wonder Wheel Animation
# ====================================
def wonder_wheel(names):
    if len(names) < 2:
        console.print("[red]Not enough names![/red]")
        return
    
    console.print(f"\n[bold magenta]🎰 WONDER WHEEL STARTING WITH {len(names)} ENTRANTS! 🎰[/bold magenta]\n")
    time.sleep(2)

    # Shuffle for drama
    entrants = names * 3  # repeat list so wheel feels bigger
    random.shuffle(entrants)

    # Spin animation
    spinner = ["⡿", "⣟", "⣯", "⣷", "⣾", "⣽", "⣻", "⢿"]
    start = time.time()
    
    while time.time() - start < SPIN_DURATION:
        for i in range(8):
            if time.time() - start > SPIN_DURATION:
                break
            console.clear()
            console.print("[bold yellow]" + "█" * 50 + "[/bold yellow]")
            console.print("[bold cyan]     Y O U T U B E   W O N D E R   W H E E L     [/bold cyan]")
            console.print("[bold yellow]" + "█" * 50 + "[/bold yellow]\n")
            
            # Show 15 names flying by
            offset = random.randint(0, len(entrants)-15)
            for j, name in enumerate(entrants[offset:offset+15]):
                marker = "👈" if j == 7 else "  "
                console.print(f"{marker} {name[:25]:<25}")
            
            console.print(f"\n[bold green]{spinner[i % 8]} SPINNING... {SPIN_DURATION - int(time.time()-start)}s left[/bold green]")
            time.sleep(0.12)

    # Final winner
    winner = random.choice(names)
    console.clear()
    console.print("[bold red]" + "🎉" * 50 + "[/bold red]")
    console.print(f"[bold white on red] 🎊 WINNER: {winner.upper()} 🎊 [/bold white on red]")
    console.print("[bold red]" + "🎉" * 50 + "[/bold red]")
    
    # Confetti
    for _ in range(20):
        console.print(random.choice(["🎉", "🏆", "🔥", "💥", "🌟", "🎊"]) * 10)
        time.sleep(0.1)

# ====================================
# MAIN
# ====================================
if __name__ == "__main__":
    console.print("[bold blue]YouTube Wonder Wheel v2.0 by Grok[/bold blue]")
    
    if USE_LIVE_CHAT:
        names = get_live_names()
    else:
        if DEVELOPER_KEY == "YOUR_YOUTUBE_API_KEY":
            console.print("[red]Put your YouTube API key in the script to use comment mode![/red]")
            sys.exit()
        names = get_comment_names()
    
    if len(names) < MIN_MESSAGES:
        console.print(f"[yellow]Only {len(names)} names found. Need at least {MIN_MESSAGES}. Keep collecting![/yellow]")
    else:
        wonder_wheel(names)