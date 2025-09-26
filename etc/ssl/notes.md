## How To Create a Self-Signed SSL Certificate for Nginx
Link: https://www.digitalocean.com/community/tutorials/how-to-create-a-self-signed-ssl-certificate-for-nginx-in-ubuntu-16-04?utm_source=pocket_mylist

## Getting Chrome to accept self-signed localhost certificate
Link: https://stackoverflow.com/questions/7580508/getting-chrome-to-accept-self-signed-localhost-certificate/60516812#60516812

## Using acmesh to issue ssl certificate
Link: https://github.com/acmesh-official/acme.sh/wiki/How-to-issue-a-cert

## Success practice, using nginx option
Steps:
- Login as root
- Install acmesh: `wget -O -  https://get.acme.sh | sh -s email=my@example.com`
- Configure nginx vhost for site1.dsysang.xyz
- `acme.sh --issue -d site1.dsysang.xyz --nginx`
- `acme.sh --install-cert -d site1.dsysang.xyz --cert-file /etc/nginx/ssl/site1.dsysang.xyz/_cert.crt --key-file /etc/nginx/ssl/site1.dsysang.xyz/_key.key --reloadcmd "service nginx force-reload"`
- (optional) check crontab of "daily cron job to check and renew the certs if needed"
