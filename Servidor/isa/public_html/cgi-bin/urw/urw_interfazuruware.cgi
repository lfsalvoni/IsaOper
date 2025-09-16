#!C:\perl\bin\perl.exe
##############################################################################
# Programa Principal - INTERFAZ URUWARE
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
use utf8;
use Encode;

my $conexionbd = Std::BD->conecto();

my 	$uruware 	= Urw::Uruware->new($conexionbd->conexion());

(my $arreglo, my $cant) = $uruware->getEmpresasUruware();


for ( my $x=0; $x< $cant; $x++ ) {
	
	
	my $base;
	my $url;
	
	$base	= $Urw::Config::base_tango_urw[$arreglo->[$x]{'id_empresa'}]; 		
	$url	= $Urw::Config::path[$arreglo->[$x]{'id_empresa'}]."api_uru.php"; 

	$uruware->setProperty( 'BASE', $base ); 
	
	##my $grupo_usu	 = $usuario->getGrupoUsuario();	
	##Consulta la tabla de interfaz para ver los comprobantes a enviar
	(my $arreglo, my $cant) = $uruware->recInterfazUru($base);
	
	##si hay comprobantes empiezo
	if ($cant > 0){
		##Recorro el array de la tabla de interfaz
		for (my $x=0; $x<$cant; $x++)
		{ 
	
			##Seteo Datos del webservice
			my $headers = {'Content-type' => 'application/x-www-form-urlencoded'};
			my $client = REST::Client->new();		
			##my $usuario_web_aux = Cmp::Usuarios_Web->new();
			
			##$client->addHeader('X-ISA-API-KEY', $usuario_web_aux->setApiKey("6")); #### IMPORTANTE YA QUE ESTO ES LA CLAVE QUE AUTENTICA
			$client->addHeader('Content-Type', 'application/json');
			$client->addHeader('charset', 'UTF-8');
			$client->addHeader('Accept', 'application/json');
			
			##Traigo los datos del comprobante a enviar
			my $cmp = $uruware->getComprobante($arreglo->[$x]{'id_gva12'}); 
	
			##Empiezo a armar el JSON en el cual voy a enviar los datos del comprobante y sus lineas
			
			my $req = ' { "comprobante" : ';
			
			my $idtipo_documento = "";
			
			if ($cmp->{'cod_pais'} eq 'UY'){
				$idtipo_documento = 2;
			}else{
				$idtipo_documento = 4;
			}
			
			
			$req 	.= '{
				"idcomprobante"		: "'.$arreglo->[$x]{'id_proceso'}.'",
				"id_gva12"			: "'.$arreglo->[$x]{'id_gva12'}.'",
				"t_comp" 		 	: "'.$cmp->{'t_comp'}.'",
				"n_comp" 			: "'.$cmp->{'n_comp'}.'",
				"cuit" 				: "'.$cmp->{'cuit'}.'",
				"razon_soci" 		: "'.$cmp->{'razon_soci'}.'",
				"domicilio"			: "'.$cmp->{'domicilio'}.'",
				"localidad"			: "'.$cmp->{'localidad'}.'",
				"c_postal"			: "'.$cmp->{'c_postal'}.'",
				"talonario"			: "'.$cmp->{'talonario'}.'",
				"importe_total"		: "'.$cmp->{'importe_total'}.'",
				"moneda"			: "'.$cmp->{'moneda'}.'",
				"cotiz"				: "'.$cmp->{'cotiz'}.'",
				"cod_pais"			: "'.$cmp->{'cod_pais'}.'",
				"idtipo_documento"	: "'.$idtipo_documento.'",
				"adenda"			: "'.$cmp->{'adenda'}.'"
			},';
			##idtipo_documento, 4 si es "otro", 2 si es ruc
			##Aca consulto el detalle del comprobante (lineas/articulos)
			(my $arreglo_lineas, my $cant_lineas) = $uruware->getLineasComprobante($arreglo->[$x]{'t_comp'}, $arreglo->[$x]{'n_comp'});
			
			##sigo con el armado del json
			$req .= '"lineas_comprobante" : ';
			
			$req .= '{  ';
			##Recorro con un while el resulto de la consulta de las lineas del comprobante
			
			
			while ( (my $k, my $v) = each $arreglo_lineas   ) {
			
				$req .= ' "'.$k.'" : { ';
	
				while ( (my $k2, my $v2) = each $v ) {
					##Sigo con el armado del JSON, tambien mando el idcomprobante ya que me va a servir para asociar los datos al momento de enviarlos a relacionarlos para enviarlos a uruware
					$v2 =~ s/´/'/g; ##si el campo tiene una fancy quote, la reemplazo por una normal
					$v2 = Encode::decode(cp1252 => $v2);
					$req .= '"'.$k2.'" : "'.$v2.'", ';
			
				}
	
				$req .= ' "idcomprobante"	: "'.$arreglo->[$x]{'id_proceso'}.'" } ';
				
				if ($k < ($cant_lineas - 1)){
					$req .= ', ';
				}
			}
			
			$req .= ' } ';
			
			
			
			##Aca consulto las referencias del comprobante si es n/c
			
			if ($cmp->{'t_comp'} eq 'N/C' or $cmp->{'t_comp'} eq 'NCI'){
				
				(my $arreglo_ref, my $cant_ref) = $uruware->getReferenciasComprobante($arreglo->[$x]{'t_comp'}, $arreglo->[$x]{'n_comp'});
				
				##sigo con el armado del json
				$req .= ', "referencias_comprobante" : ';
				
				$req .= '{  ';
				##Recorro con un while el resulto de la consulta de las lineas del comprobante
				while ( (my $k, my $v) = each $arreglo_ref ) {
				
					$req .= ' "'.$k.'" : { ';
					
					while ( (my $k2, my $v2) = each $v ) {
						##Sigo con el armado del JSON, tambien mando el idcomprobante ya que me va a servir para asociar los datos al momento de enviarlos a relacionarlos para enviarlos a uruware
						$v2 =~ s/´/'/g; ##si el campo tiene una fancy quote, la reemplazo por una normal
						$v2 = Encode::decode(cp1252 => $v2);
						$req .= '"'.$k2.'" : "'.$v2.'", ';
				
					}
					
					$req .= ' "idcomprobante"	: "'.$arreglo->[$x]{'id_proceso'}.'" } ';
	
					if ($k < ($cant_ref - 1)){
						$req .= ', ';
					}			
					
				}
					
				$req .= ' } ';
			}
			
		
			$req .= '} ';
			##Termino de formar el JSON
			##Seteo la URL del webservice
			utf8::encode($req); 
			##Por post envio a la url el json
			$client->POST($url, $req);
			
			my $error = "";
			
			$error = $client->responseContent();
					
					print $error; 
			if (!$error){
				$uruware->updateInterfazProc($arreglo->[$x]{'id_proceso'});
			}else{
				##$uruware->mailErrorProceso();
			}
			
		}
		
			
	}
}
 
print "Fin del proceso";


1;