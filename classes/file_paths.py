
from deadlock_bot.my_constants import BASE
from pathlib import Path

class BotPaths():
    #hotboot_file = BASE / "com_files" / "hotBoot.txt"
    #restart_file = BASE / "com_files" / "restart.txt"
    #lookForUpdates=BASE / "com_files" / "update.txt"
    flagsFile="flags.json"
    
    update_check_file= BASE / "com_files" / "update_check.txt"

    
    user_data_file = "user_data.json"
    user_data_path = BASE / "data" / user_data_file
    brain_sync_file="bSync.txt"

    pause_file = BASE / "data" / "pauseTimes.txt"

    face_file = BASE / "data" / "faces.json"

    degen_timer_file="degen_timer.txt"
    degen_timer_path=BASE / "data" / "degen" / degen_timer_file

    degen_leaderboard_file="degen_leaderboard.json"
    degen_leaderboard_path=BASE / "data" / "degen" / degen_leaderboard_file
    
    poor_taste_leaderboard_file="poor_taste.json"
    

    characters_file_json = BASE / "data" / "from_game" / "characters.json"
    items_file = BASE / "data" / "from_game" / "items.txt"
    map_graph_file = BASE / "data" / "from_game" / "map_graph.json"
    ranks_file=BASE / "data" / "from_game" / "ranks.json"

    sounds_folder=BASE / "data" / "sounds"
    class vcSounds():
        SILLY=Path("voicechat") / "silly.mp3"
        SILLYER=Path("voicechat") / "silly2.mp3"
        FIH=Path("voicechat") / "fish_long.mp3"
        FISH=Path("voicechat") / "FISH.mp3"
        PORTAL=Path("voicechat") / "portal.mp3"
        PING=Path("voicechat") / "dc_ping.mp3"
        TEST="placeholder.mp3"
        JOIN="join.mp3"
        JOIN_REM="join_rem.mp3"

        ELEVATOR0=Path("voicechat") / "elevator_music0.mp3"
        ELEVATOR1=Path("voicechat") / "elevator_music1.mp3"
        ELEVATORLONG=Path("voicechat") / "elevator_music1long.mp3"

        WOO=Path("voicechat") / "gnome_woo.mp3"

        SILENCE=Path("voicechat") / "silence.mp3"

    pfp_folder=BASE / "data" / "images" / "pfp"

    credits_file=BASE / "data" / "3rd_party_credits.json"

    
    autoMessage_file=BASE / "data" / "send_these_at_time.json"
    autoMessage_file_gitignored=BASE / "data" / "send_these_at_time_gitignored.json"

    autoOrgTimeStamp_file="autoOrgTS.txt"
    autoOrgID_file="autoOrgID.txt"
    autoOrgLastMentionDate_file="autoOrgLastMention.txt"
    
    exception_file=BASE / "debug" / "exception.txt"


    class CHILDREN_BOT_PATHS():
        COMS_FOLDER= BASE / "secondaries" / "coms"
        CHILD_BASE=BASE / "secondaries"
        MUSIC="music_bot" #.py this not needed where we use it




