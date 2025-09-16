#!C:\Perl\bin\perl.exe
##############################################################################
# Programa Principal
##############################################################################
use strict;
use lib qw(G:/Servidor/isa/modulos);

use CGI;
use Std::Config;
use Std::Forms;
use Std::ComboOpciones;
use Std::ComboTabla;
use Std::Fecha;
use Std::Hora;
use Std::Numero;
use Seg::Usuario;
use Seg::Mensaje;
use Seg::Permisos;
use Cmp::Config;
use Cmp::Comprobantes_Web;
use Cmp::Usuarios_Web;
use Std::HTMLObject;
#use Spreadsheet::WriteExcel;
#use MIME::QuotedPrint;
#use MIME::Base64;
use Date::Simple('date','today','ymd');

use CGI::Carp qw(fatalsToBrowser);
print "Content-type: text/html\n\n";
###use diagnostics;
use warnings;
use REST::Client;
use JSON;
use Data::Dumper;
use MIME::Base64;

my $conexionbd = Std::BD->conecto(); 

my $usuario_web_aux = Cmp::Usuarios_Web->new();

#my $usuario = Seg::Usuario->new($conexionbd->conexion());
#$usuario->getsesion();

### RECORRO LA LISTA DE COMPROBANTES PENDIENTES DE SINCRONIZACION
##foreach my $sucursal_actual ( 1, $Cmp::Config::ID_SUCURSAL_NAVIJET ) 
##foreach my $sucursal_actual ( 1, $Cmp::Config::ID_SUCURSAL_NAVIJET , 10) 
foreach my $sucursal_actual ( 1, $Cmp::Config::ID_SUCURSAL_NAVIJET , 10) 
{
		
		### PREPARO EL LLAMADO AL WEB SERVICE
		$Std::Config::debugging_digikol->ShowOnDebug('Comienzo con sucursal ' .$sucursal_actual . '<br />');
		$Std::Config::debugging_digikol->ShowOnDebug('Webservice: ' . $usuario_web_aux->setWebService($sucursal_actual) . '<br />');
	
		my $headers = {'Content-type' => 'application/x-www-form-urlencoded'};
		my $client = REST::Client->new();
		$client->addHeader('X-ISA-API-KEY', $usuario_web_aux->setApiKey($sucursal_actual)); #### IMPORTANTE YA QUE ESTO ES LA CLAVE QUE AUTENTICA
		$client->setHost($usuario_web_aux->setWebService($sucursal_actual));

		### LLAMO AL WEBSERVICE DE COMPROBANTES PENDIENTES DE SINCRONIZACION
		$client->GET('/isa_api/ComprobantesPendientes', $headers);

		print 'Responde....' . $client->responseContent();
		my $response = from_json($client->responseContent());
		
		print 'Responde....' . $response;

		if ($Std::Config::DebugFlag eq "Y")
			{
				print "Respuesta Completa: ";
				print Dumper($response);
				print "<hr>";
			}

			
		if ($response->{'estado'} ne "correcto")
			{
				print "Error al procesar el Web Service.";
				next;
			}
		$Std::Config::debugging_digikol->ShowOnDebug('Procedo a procesar el resultado<br>');

		if (!$response->{'comprobantes'})
			{
				print "No hay comprobantes a procesar.";
				next;
			}
			
		### RECORRO LA LISTA DE COMPROBANTES PENDIENTES DE SINCRONIZACION
		my @lista_comprobantes = @{ $response->{'comprobantes'} };

		### ¿HAY COMPROBANTES?
		if (@lista_comprobantes > 0)
			{
				my $obj_comp_web = Cmp::Comprobantes_Web->new($conexionbd->conexion());
				$obj_comp_web->armoHashSucursales();
						
				foreach my $elemento (@lista_comprobantes)
				{
					$Std::Config::debugging_digikol->ShowOnDebug('Trato el comprobante: ' .  $elemento->{'id_comprobante'} . '<br>');
					
					$client->GET('/isa_api/TraerComprobante/' . $elemento->{'id_comprobante'}, $headers);
					
					$response = from_json($client->responseContent());
					
					print "Respuesta Completa: ";
					print Dumper($response);
					print "<hr>";
					my $new_path;
					my $ruta_archivo;
					
					if ( $response->{'id_sucursal'} eq 1 or $response->{'id_sucursal'} eq 7){
						$new_path = Ope::Documento->getImgRoute($Cmp::Config::prefijo_img_web  . $elemento->{'id_comprobante'});
						$ruta_archivo = $obj_comp_web->getRutaDirSucursal($response->{'id_sucursal'}) . '/'. $new_path . '/' . $Cmp::Config::prefijo_img_web  . $elemento->{'id_comprobante'} . '.' . $Cmp::Config::ext_img_web;

					}elsif ( $response->{'id_sucursal'} eq 10){
						$ruta_archivo = $Cmp::Config::dirimagenesweb_ush . '/' . $Cmp::Config::prefijo_img_web  . $Cmp::Config::prefijo_cruising  . $elemento->{'id_comprobante'} . '.' . $Cmp::Config::ext_img_web;
					}



					open (OUTFILE, " > " . $ruta_archivo);
					binmode(OUTFILE);
					print OUTFILE decode_base64($response->{'archivo'});
					close (OUTFILE);
					
					print "Ruta Destino: " . $ruta_archivo;

					$Std::Config::debugging_digikol->ShowOnDebug('Ruta: ' .  $ruta_archivo . '<br>');	
					$Std::Config::debugging_digikol->ShowOnDebug('Estado del comprobante: ' .  $response->{'estado'} . '<br>');	
					
					my $obj_fecha_alta 	= Std::Fecha->new( $conexionbd->conexion() ,  $response->{'fecha_alta'});
					my $obj_fecha_modif = Std::Fecha->new( $conexionbd->conexion() ,  $response->{'fecha_modificacion'});
					
					
					$Std::Config::debugging_digikol->ShowOnDebug('Fecha : ' .  $obj_fecha_alta->getFecha('DB') . '<br>');	
					$Std::Config::debugging_digikol->ShowOnDebug('Fecha 2 : ' .   $obj_fecha_alta->getFecha() .'<br>');	
					
					my $id_comprobante = $response->{'id_comprobante'};
					if ($response->{'id_sucursal'} eq '10'){
						$id_comprobante = $Cmp::Config::prefijo_cruising.$response->{'id_comprobante'};
					}
					
					#===========================================
					# Grabo la Tabla de Comprobantes
					#===========================================
					
					if (!$response->{'id_tipo_comp_afip'}){
						$response->{'id_tipo_comp_afip'} = 1;
					}
					my $importe_total = 0;
					
					if ($response->{'importe_total'}){
						$importe_total = $response->{'importe_total'};
					}
					
					my $id_operacion = "NULL";
					if ($response->{'nro_ext_ope'}){
						if ($sucursal_actual eq 10){
							$response->{'nro_ext_ope'} =~ tr/NL/US/;
						}
						$id_operacion = $obj_comp_web->getIdOperacion($response->{'nro_ext_ope'});
					}
					my $query       = Std::Query->new( $conexionbd->conexion() );
					my $txtconsulta = "";
					$txtconsulta .= "INSERT INTO cmp_comprobantes_web ( ";
					$txtconsulta .= "   id_comprobante, ";
					$txtconsulta .= "   id_sucursal, ";
					$txtconsulta .= "   cod_provee, ";
					$txtconsulta .= "   cod_tipo_comprobante, ";
					$txtconsulta .= "   id_tipo_comp_afip, ";
					$txtconsulta .= "   nro_comprobante, ";
					$txtconsulta .= "   fecha_emision, ";
					$txtconsulta .= "   cod_estado, ";
					$txtconsulta .= "   observaciones, ";
					$txtconsulta .= "   ruta_archivo, ";
					$txtconsulta .= "   id_moneda, ";
					$txtconsulta .= "   cotizacion, ";
					$txtconsulta .= "   buque, ";
					$txtconsulta .= "   id_user_alta, ";
					$txtconsulta .= "   ip_alta, ";
					$txtconsulta .= "   fecha_alta, ";
					$txtconsulta .= "   id_user_modificacion, ";
					$txtconsulta .= "   ip_modificacion, ";
					$txtconsulta .= "   fecha_modificacion, ";
					$txtconsulta .= "   importe_total, ";
					$txtconsulta .= "   qr, ";
					$txtconsulta .= "   nro_ext_operacion, ";
					$txtconsulta .= "   operacion, ";
					$txtconsulta .= "   edit_qr ";			   
					$txtconsulta .= ") VALUES ( ";
					$txtconsulta .= "   '" . $id_comprobante						. "' ,";
					$txtconsulta .= "    " . $response->{'id_sucursal'} 			. " ,";
					$txtconsulta .= "   '" . $response->{'cod_provee'} 				. "',";
					$txtconsulta .= "   '" . $response->{'cod_tipo_comprobante'} 	. "',";
					$txtconsulta .= "   '" . $response->{'id_tipo_comp_afip'} 		. "',";
					$txtconsulta .= "   '" . $response->{'nro_comprobante'} 		. "',";
					$txtconsulta .= "   '" . $response->{'fecha_emision'} 			. "',";
					$txtconsulta .= "   'RE',";
					$txtconsulta .= "   '" . $response->{'observaciones'} 			. "',";
					$txtconsulta .= "   '" . $response->{'ruta-archivo'} 			. "',";
					$txtconsulta .= "    " . $response->{'id_moneda'} 				. " ,";			
					$txtconsulta .= "    " . $response->{'cotizacion'} 				. " ,";
					$txtconsulta .= "   '" . $response->{'buque'} 					. "',";
					$txtconsulta .= "    " . $response->{'id_user_alta'} 			. " ,";
					$txtconsulta .= "   '" . $response->{'ip_alta'} 				. "',";
					$txtconsulta .= "    getdate()		,";
					$txtconsulta .= "    " . $response->{'id_user_modificacion'} 	. " ,";
					$txtconsulta .= "   '" . $response->{'ip_modificacion'} 		. "',";
					$txtconsulta .= "    getdate(),		";
					$txtconsulta .= "  	 " . $importe_total 		. ",";
					$txtconsulta .= "   '" . $response->{'qr'} 		. "',";
					$txtconsulta .= "   '" . $response->{'nro_ext_ope'} 		. "',";
					$txtconsulta .= "   $id_operacion,";
					$txtconsulta .= "   '" . $response->{'edit_qr'} 		. "'";	   
					$txtconsulta .= " ) ";
					
					$Std::Config::debugging_digikol->ShowOnDebug('grabo comprobante web --> ' .  $txtconsulta .  " <br>");

					$query->ejecuta($txtconsulta);			
										
					if ($response->{'impuestos'})
						{
							### RECORRO LA LISTA DE IMPUESTOS
							my @lista_impuestos = @{ $response->{'impuestos'} };
							
							### ¿HAY IMPUESTOS?
							if (@lista_impuestos > 0)
								{				
									my $linea = 0;
									
									foreach my $obj_impuesto (@lista_impuestos)
									{
										$linea++;
										
										$Std::Config::debugging_digikol->ShowOnDebug('Trato el impuesto del comprobante: ' .  $elemento->{'id_comprobante'} . ' / ' . $obj_impuesto->{'id_tipo_impuesto'} . '<br>');
										
										print " - Nombre: " . $obj_impuesto->{'nombre_tipo_impuesto'} . "<br>";
										print " - Importe: " . $obj_impuesto->{'importe'} . "<br>";

										#===========================================
										# Grabo la Tabla de Impuestos
										#===========================================
										my $query       = Std::Query->new( $conexionbd->conexion() );
										my $txtconsulta = "";
										$txtconsulta .= "INSERT INTO cmp_imp_comprobantes_web ( ";
										$txtconsulta .= "   id_comprobante, ";
										$txtconsulta .= "   linea, ";
										$txtconsulta .= "   id_tipo_impuesto, ";
										$txtconsulta .= "   nombre_tipo_impuesto, ";
										$txtconsulta .= "   importe, ";
										$txtconsulta .= "   observaciones ";
										$txtconsulta .= ") VALUES ( ";
										$txtconsulta .= "    " . $elemento->{'id_comprobante'} 			. " ,";
										$txtconsulta .= "    " . $linea						 			. " ,";
										$txtconsulta .= "    " . $obj_impuesto->{'id_tipo_impuesto'} 	. " ,";
										$txtconsulta .= "   '" . $obj_impuesto->{'nombre_tipo_impuesto'} . "',";
										$txtconsulta .= "    " . $obj_impuesto->{'importe'} 			. " ,";
										$txtconsulta .= "   '" . $obj_impuesto->{'observaciones'} 			. "' ";
										$txtconsulta .= " ) ";
																		
										$Std::Config::debugging_digikol->ShowOnDebug('grabo impuesto comprobante web --> ' .  $txtconsulta .  " <br>");
										
										$query->ejecuta($txtconsulta);
									}					
								}
						}				

					### ACTUALIZO
					$client->POST('/isa_api/CambioEstadoComprobante', 'id_comprobante=' . $response->{'id_comprobante'} . '&cod_estado=RE', $headers);

					my $response = from_json($client->responseContent());
					print "<hr>Cambio el estado!!! ";
					print "---> Respuesta Completa: ";
					print Dumper($response);			
				}
			}
	}
	
print "<br>FIN!!!";

1;