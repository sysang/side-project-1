import argparse
import subprocess
import os


parser = argparse.ArgumentParser()
parser.add_argument('--listen_port', default=80, type=int)
args = parser.parse_args()

listen_port = args.listen_port

if listen_port == 80:
    CONF_TPL = """
    server {{
        listen {listen_port};
        server_name {domain};
        include conf.d/location_proxy_pass.conf;
    }}
    """
elif listen_port == 443:
    CONF_TPL = """
    server {{
        listen 80;
        server_name {domain} www.{domain};

        location / {{
          return 301 https://{domain}$request_uri;
        }}
    }}

    server {{
        listen {listen_port} ssl;
        server_name {domain};

        ssl_certificate         {domain_cert_path}/fullchain.pem;
        ssl_certificate_key     {domain_cert_path}/privkey.pem;

        ssl_protocols TLSv1.2 TLSv1.3;
        ssl_ciphers 'TLS13+AESGCM+AES128:EECDH+AES128';
        ssl_prefer_server_ciphers on;
        ssl_session_cache shared:SSL:50m;
        ssl_session_timeout 1d;
        ssl_session_tickets off;
        ssl_ecdh_curve X25519:sect571r1:secp521r1:secp384r1;

        include conf.d/location_proxy_pass.conf;
    }}
    """
else:
    raise Exception(f'Invalid listen_port: {listen_port}')

FILE_NAME_TPL = 'templates/{domain_conf}.nginx.template'

domains = None
with open('etc/domain-list-to-be-added.txt', 'r') as reader:
    domains = reader.readlines()

# domains = [
#    'architectendirect.nl',
#    'bitumen-dakbedekking.nl',
#    'bitumineuze-dakbedekking.nl',
#]

CERT_DIR = '/etc/certs/'

issuing_cmd_tpl = '/etc/certbot/acme.sh --issue -d {domain} --nginx /etc/nginx/conf.d/{domain_conf}.nginx --home /etc/certbot/ --server buypass'
installing_cmd_tpl = '/etc/certbot/acme.sh --install-cert -d {domain} --fullchain-file {domain_cert_path}/fullchain.pem --key-file {domain_cert_path}/privkey.pem --home /etc/certbot/'

for d in domains:
    domain = d.strip()
    domain_conf = domain.replace('.', '-')
    domain_cert_path = CERT_DIR + domain_conf
    info = {
            'listen_port': listen_port,
            'domain': domain,
            'domain_conf': domain_conf,
            'domain_cert_path': domain_cert_path,
    }

    conf_file_path = FILE_NAME_TPL.format(**{'domain_conf': domain_conf})
    print('[INFO] create conf file: ', conf_file_path)
    with open(conf_file_path, 'w') as new_file:
        vhost_conf = CONF_TPL.format(**info)
        new_file.write(vhost_conf)

    if listen_port == 80:
        continue

    if not os.path.exists(domain_cert_path):
        os.makedirs(domain_cert_path)
        print("The new directory is created: ", domain_cert_path)

    issuing_cmd = issuing_cmd_tpl.format(**info)
    process = subprocess.Popen(issuing_cmd.split(), stdout=subprocess.PIPE)
    output, error = process.communicate()
    print(output)

    installing_cmd = installing_cmd_tpl.format(**info)
    process = subprocess.Popen(installing_cmd.split(), stdout=subprocess.PIPE)
    output, error = process.communicate()
    print(output)

print('Done.')

