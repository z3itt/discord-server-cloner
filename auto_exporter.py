import os
import urllib.request
import zipfile
import subprocess
import sys

DCE_URL = "https://github.com/Tyrrrz/DiscordChatExporter/releases/latest/download/DiscordChatExporter.Cli.win-x64.zip"
DCE_DIR = "DiscordChatExporter"
DCE_EXE = os.path.join(DCE_DIR, "DiscordChatExporter.Cli.exe")

def download_and_extract():
    if os.path.exists(DCE_EXE):
        return

    print("Downloading DiscordChatExporter infrastructure... Please wait.")
    zip_path = "dce.zip"
    try:
        urllib.request.urlretrieve(DCE_URL, zip_path)
        print("Download complete. Extracting...")
        
        with zipfile.ZipFile(zip_path, 'r') as zip_ref:
            zip_ref.extractall(DCE_DIR)
            
        os.remove(zip_path)
        print("Infrastructure ready!\n")
    except Exception as e:
        print(f"An error occurred during download: {e}")
        sys.exit(1)

def run_exporter():
    print("==================================================")
    print("  Discord Server Archiver (Export Tool)")
    print("==================================================")
    print("WARNING: This process requires a USER TOKEN, not a bot token.\n")
    
    token = input("1) Enter the User Token of your alternate account: ").strip()
    # Bazı kullanıcılar token'ı tırnak içinde yapıştırabiliyor, temizleyelim
    token = token.replace('"', '').replace("'", "")
    if not token:
        print("Error: Token cannot be empty!")
        return
        
    guild_id = input("2) Enter the ID of the old server (where data will be pulled from): ").strip()
    if not guild_id:
        print("Error: Server ID cannot be empty!")
        return
        
    export_dir = "EskiSunucuArsivi"
    if not os.path.exists(export_dir):
        os.makedirs(export_dir)
        
    print("\n--------------------------------------------------")
    print("Export process starting...")
    print("This process MAY TAKE A LONG TIME depending on the number of messages and media.")
    print("Please DO NOT CLOSE this console window until the process is finished!")
    print("--------------------------------------------------\n")
    
    # DiscordChatExporter Komutu
    cmd = [
        DCE_EXE, "exportguild",
        "-t", token,
        "-g", guild_id,
        "-f", "Json",
        "-o", export_dir,
        "--media",
        "--reuse-media"
    ]
    
    try:
        # Alt işlemi (subprocess) çağırarak ekrandaki logları anlık olarak kullanıcıya gösteriyoruz
        subprocess.run(cmd, check=True)
        print("\n==================================================")
        print(" EXPORT SUCCESSFULLY COMPLETED!")
        print(f" All data and media have been saved to this folder:")
        full_path = os.path.join(os.getcwd(), export_dir)
        print(f" -> {full_path}")
        print("==================================================")
        print("You can now run the bot and type the following command on Discord:")
        print(f"!basla {full_path}")
        input("\nPress ENTER to exit...")
    except subprocess.CalledProcessError as e:
        print(f"\nAn error occurred during export. Please check the following:")
        print("1. Is the User Token you entered valid?")
        print("2. Is the Server ID you entered correct?")
        print("3. Is your alternate account in that server?")
        input("\nPress ENTER to exit...")
    except Exception as e:
        print(f"An unexpected error occurred: {e}")
        input("\nPress ENTER to exit...")

if __name__ == "__main__":
    download_and_extract()
    run_exporter()
