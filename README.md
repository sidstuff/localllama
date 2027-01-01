# My LocalLLaMa Setup

* so i can ssh into my rpi 4b
  * to a nix shell containing python3 and searxng
  * then run dspy.rlm using a tool to crawl search results
* with an api served from my nanopi m6
  * running llama-swap containers, and dockcheck, on dietpi

## NanoPi M6

```sh
wget https://dietpi.com/downloads/images/DietPi_NanoPiM6-ARMv8-Trixie.img.xz
xz -d DietPi_NanoPiM6-ARMv8-Trixie.img.xz
dd bs=4M if=DietPi_NanoPiM6-ARMv8-Trixie.img of=/dev/mmcblk0 conv=fsync oflag=direct status=progress
mount --mkdir /dev/mmcblk0p2 /mnt/dietpisetup
wget -qO- https://raw.githubusercontent.com/sidstuff/localllama/HEAD/dietpi.override | while IFS= read -r line
do sed -i "s|^#\\?${line%%=*}=.*|$line|" /mnt/dietpisetup/dietpi.txt; done && umount /dev/mmcblk0p2
```

```sh
e2fsck -f /dev/mmcblk0p1
resize2fs /dev/mmcblk0p1 60G
parted /dev/mmcblk0 resizepart 1 64GiB
echo "64G,+,L" | sfdisk --append /dev/mmcblk0
mkfs.f2fs -s 2 -i -O extra_attr,inode_checksum,sb_checksum /dev/mmcblk0p3
mount --mkdir /dev/mmcblk0p3 /mnt/gguf && cd /mnt/gguf
wget https://raw.githubusercontent.com/sidstuff/localllama/HEAD/SHA256SUMS
cat SHA256SUMS | while read sha path; do case sha in \#*) continue ;; esac; loc=${path#*/*/}; repo=${path%/$loc}
[ "$loc" ] && [ "$repo" ] && mkdir -p ${path##*/} && wget -P ${path##*/} hf.co/$repo/resolve/main/$loc; done
sha256sum -c SHA256SUMS && cd ~ && umount /dev/mmcblk0p3
```

## RPi 4B

```sh
git clone https://github.com/nvmd/nixos-raspberrypi
cd nixos-raspberrypi
nix --accept-flake-config build .#installerImages.rpi4
```

```sh
for fname in settings.yml harness.py; do wget https://raw.githubusercontent.com/sidstuff/localllama/HEAD/$fname; done
nix-shell -p python3 searxng --run "SEARXNG_SETTINGS_PATH=$(pwd)/settings.yml searxng-run"
mkdir workdir && python3 harness.py $(pwd)/workdir "Look up today's breaking news and summarize them to a file named NEWS.md in your working directory."
```
