# Memory error when installing pytorch
## https://www.digitalocean.com/community/tutorials/how-to-add-swap-space-on-ubuntu-18-04
- Step 1: Checking the System for Swap Information
  `swapon --show`
  `free -h`
- Step 2: Checking Available Space on the Hard Drive Partition
  `df -h`
- Step 3: Creating a Swap File
  `fallocate -l 2G /swapfile`
- Step 4: Enabling the Swap File
  `chmod 600 /swapfile`
  `ls -lh /swapfile`
  `mkswap /swapfile`
  `swapon /swapfile`
- Step 5: Making the Swap File Permanent
  `cp /etc/fstab /etc/fstab.bak`
  `echo '/swapfile none swap sw 0 0' | sudo tee -a /etc/fstab`
- Step 6: Tuning your Swap Settings
  `nvim /etc/sysctl.conf`
  `vm.swappiness=15`
  `vm.vfs_cache_pressure=50`

# Performance optimization for vm
- https://serverfault.com/questions/696156/kswapd-often-uses-100-cpu-when-swap-is-in-use
- https://lonesysadmin.net/2013/12/06/use-elevator-noop-for-linux-virtual-machines/

- Edit /etc/default/grub and add the following kernel parameters to the GRUB_CMDLINE_LINUX_DEFAULT line:
  elevator=noop zswap.enabled=1 transparent_hugepage=madvise
- https://www.addictivetips.com/ubuntu-linux-tips/enable-zswap-on-linux/
  > dmesg | grep zswap --> check zwap on ubuntu
- https://www.golinuxcloud.com/check-transparent-hugepage-status-rhel-centos/
  > cat /sys/kernel/mm/transparent_hugepage/enabled -> Check Transparent HugePage status for AnonHugePages
  > it seems that all has been done when come to DigitalOcean Droplet

- update-grub2  

