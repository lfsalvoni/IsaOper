#!C:\perl\bin\perl.exe
##############################################################################
# Programa Principal - ENVIAR COMPROBANTAES A URUWARE
# Release : Luciano Salvoni
##############################################################################
use strict;
use lib qw(G:/Servidor/isa/modulos);

use CGI;
use POSIX;
use Std::Config;
use Tango::Config;
use Std::Forms;
use Std::ComboOpciones;
use Std::ComboTabla;
use Std::Fecha;
use Std::Numero;
use Seg::Usuario;
use Seg::Mensaje;
use Seg::Permisos;
use Ope::Config;
use Ope::Operacion;
use Ope::Prestador;
use Ope::Certificado;
use Ope::Buque;
use Urw::Uruware;
use Cmp::Config;
use Urw::Config;
use Std::HTMLObject;
use Seg::ABM;
use Spreadsheet::WriteExcel;
use MIME::QuotedPrint;
use Excel::Writer::XLSX;
use MIME::Base64;
use REST::Client;
use JSON;


my $conexionbd = Std::BD->conecto();

##my $usuario = Seg::Usuario->new($conexionbd->conexion());
##$usuario->getsesion();

##my $grupo_usu	 = $usuario->getGrupoUsuario();	

my $uruware = Urw::Uruware->new($conexionbd->conexion());

(my $arreglo, my $cant) = $uruware->getEmpresasUruware();


for ( my $x=0; $x< $cant; $x++ ) {


	##Seteo Datos del webservice
	my $headers = {'Content-type' => 'application/x-www-form-urlencoded'};
	my $client = REST::Client->new();		
	##my $usuario_web_aux = Cmp::Usuarios_Web->new();
	
	##$client->addHeader('X-ISA-API-KEY', $usuario_web_aux->setApiKey("6")); #### IMPORTANTE YA QUE ESTO ES LA CLAVE QUE AUTENTICA
	$client->addHeader('Content-Type', 'application/json');
	$client->addHeader('charset', 'UTF-8');
	$client->addHeader('Accept', 'application/json');
	
	
	##Seteo la URL del webservice
	my $url=$Urw::Config::path[$arreglo->[$x]{'id_empresa'}]."enviar_comprobantes.php"; 
	my $req = '';
	
	##Por post envio a la url
	$client->POST($url, $req);
	
	print $client->responseContent();
	
	
	print "Fin del proceso";

}

1;