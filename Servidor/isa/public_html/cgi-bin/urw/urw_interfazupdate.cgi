#!C:\perl\bin\perl.exe
##############################################################################
# Programa Principal - INTERFAZ UPDATE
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
use Cmp::Usuarios_Web;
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

(my $arreglo, my $cant_emp) = $uruware->getEmpresasUruware();


for ( my $x=0; $x< $cant_emp; $x++ ) {
	###my $cmp_web = Cmp::Comprobantes_Web->new();
	
	my $base;
	
	$base	= $Urw::Config::base_tango_urw[$arreglo->[$x]{'id_empresa'}]; 		
	my $url= $Urw::Config::path[$arreglo->[$x]{'id_empresa'}]."actualizar_interfaz.php"; 

	my $empresa_nombre = $arreglo->[$x]{'empresa_nombre'};
	$uruware->setProperty( 'BASE', $base ); 
	
	##Seteo Datos del webservice
	my $headers = {'Content-type' => 'application/x-www-form-urlencoded'};
	my $client = REST::Client->new();		
	##my $usuario_web_aux = Cmp::Usuarios_Web->new();
	
	##$client->addHeader('X-ISA-API-KEY', $usuario_web_aux->setApiKey("6")); #### IMPORTANTE YA QUE ESTO ES LA CLAVE QUE AUTENTICA
	$client->addHeader('Content-Type', 'application/json');
	$client->addHeader('charset', 'UTF-8');
	$client->addHeader('Accept', 'application/json');
	
	##Aca consulto los comprobantes que aun no tienen la respuesta de uruware
	(my $arreglo, my $cant) = $uruware->getCompPendientes();
	
	##si hay comprobantes empiezo
	if ($cant > 0){	
	
		
		##Empiezo a armar el JSON en el cual voy a enviar los id_gva12
	
		my $req = '{  ';
	
		##Como solo voy a enviar el id_gva12, armo el json con un for
	
		for (my $x=0; $x<$cant; $x++)
		{
			$req .= ' "'.$x.'" : "'.$arreglo->[$x]{'id_gva12'}.'" ';
			
			if ($x < ($cant - 1)){
				$req .= ', ';
			}
	
		}
		
		$req .= ' } ';
		
		
		##Termino de formar el JSON
		
		##Por post envio a la url el json
		
		$client->POST($url, $req);
		
		my $error = $client->responseContent();
		

		$error = decode_json(($error));
		
	
		while ( (my $k, my @v) = each $error   ) {
			
			print $v[0]{'id_gva12'};
			print $v[0]{'error_uruware'};
			print $v[0]{'respuesta_uruware'};
			print "<br>";
			
			$uruware->updateInterfazUruWS($v[0]{'id_gva12'},$v[0]{'error_uruware'},$v[0]{'respuesta_uruware'},$v[0]{'t_comp'},$v[0]{'n_comp'},$empresa_nombre);
		}
		
	}
			
}

print "Fin del proceso";


1;