 #!/usr/bin/perl
##############################################################################
# Nombre Clase: 	Articulo
# Ubicación:		Ope
# Descripción: 		ProveedorBuque
#
# Version:				1.00
# Fecha de Release:		21/10/2013
# Autor:				Martha Quinteros
##############################################################################
package Ope::ProveedorBuque;
use strict;
use Std::Fecha;
use Ope::Operacion;
use Tango::Config;
use Spreadsheet::WriteExcel;
use Mail::Sendmail;
use MIME::QuotedPrint;
use MIME::Base64;
#use Std::ComboOpciones;
#use Std::ComboTabla;
#use Std::Numero;
#use Seg::Usuario;
#use Seg::Mensaje;
#use Ope::Config;

sub new {
	my $class       = shift;
	my $conexion	= shift;

	my $object = {};

	bless $object, $class;
	$object->setProperty( 'CONEXION', $conexion );

	$object->inicializoPB();

	return $object;
}


sub getProperty {
  my $object = shift;
  my $campo  = shift;

  return $object->{$campo};
}

sub setProperty {
  my $object = shift;
  my $campo  = shift;
  my $valor  = shift;
  
  $object->{$campo} = $valor;

  return $object->{$campo};
}

sub getPBProperty {
  my $object = shift;
  my $campo  = shift;
  my $linea   = shift; 

  return $object->{$campo}->{$linea};
}

sub setPBProperty {
  my $object = shift;
  my $campo  = shift;
  my $linea   = shift; 
  my $valor  = shift;

  $object->{$campo}->{$linea} = $valor;
  return $object->{$campo}->{$linea};
}

sub getPBNextLine {
    my $object = shift; 
  $object->{'PB_CANTLINES'}++;
  return $object->{'PB_CANTLINES'};
}

sub getPBMaxLine {
    my $object = shift; 
  return $object->{'PB_CANTLINES'};
}

sub inicializoPB{
    my $object      	  = shift;

    $object->setProperty('PB_CANTLINES',   0 ); 

    return 1;
}

sub addProveedorBuque{
    my $object      	  = shift;
	my $id_sucursal		  = shift;
	my $nombre_sucursal	  = shift;
    my $cod_provee        = shift;
    my $nombre_provee     = shift;
    my $nombre_buque      = shift;
    my $nro_ext_operacion = shift;
    my $fecha_partida     = shift;
    my $cantidad_dias     = shift;

    my $function_name = ".   addBuqueProveedor: ";
    my $errores       = "";
    my $txtconsulta   = "";
	
	$Std::Config::debugging_digikol->ShowOnDebug($function_name . '+===============  Busco la posicion =============+<br>');
	$Std::Config::debugging_digikol->ShowOnDebug($function_name . 'Indice en addBuqueProveedor: cod_provee ' . $cod_provee . ' <br>');
	# Busco la posicion donde insertarlo
	my $i = 1; 
	BREAK: {
		for ( ;$i <= $object->getPBMaxLine(); $i++) {
			$Std::Config::debugging_digikol->ShowOnDebug($function_name . 'POSICION ' . $i . ' <br>');
			$Std::Config::debugging_digikol->ShowOnDebug($function_name . 'COD_PROVEE ' . $object->getPBProperty('COD_PROVEE', $i) . ' <br>');
	  
			# Reviso el ordenamiento
					if ( $cod_provee lt $object->getPBProperty('COD_PROVEE', $i))  {
						$Std::Config::debugging_digikol->ShowOnDebug($function_name . 'BREAK COD_PROVEE Posicion Encontrada <br>');
						last BREAK;
					}
		}
	} # BREAK
	# muevo desde el ultimo a la posicion donde debo insertar el objeto 

	$Std::Config::debugging_digikol->ShowOnDebug($function_name . 'Muevo la info existente despues de la posicion '. $i . ' <br>');
	my $indice = $object->getPBNextLine(); 
	for ( ; $indice > $i && $indice > 1; $indice--) {
		$object->setPBProperty('id_sucursal',      	$indice, $object->getPBProperty('id_sucursal', 		$indice-1));
		$object->setPBProperty('nombre_sucursal',  	$indice, $object->getPBProperty('nombre_sucursal', 		$indice-1));
		$object->setPBProperty('COD_PROVEE',       	$indice, $object->getPBProperty('COD_PROVEE', 		$indice-1));
		$object->setPBProperty('NOMBRE_PROVEE',     $indice, $object->getPBProperty('NOMBRE_PROVEE', 		$indice-1));
		$object->setPBProperty('NOMBRE_BUQUE',     	$indice, $object->getPBProperty('NOMBRE_BUQUE', 	$indice-1));
		$object->setPBProperty('NRO_EXT_OPERACION', $indice, $object->getPBProperty('NRO_EXT_OPERACION',$indice-1));
		$object->setPBProperty('FECHA_PARTIDA',     $indice, $object->getPBProperty('FECHA_PARTIDA', 	$indice-1));
		$object->setPBProperty('CANTIDAD_DIAS',   	$indice, $object->getPBProperty('CANTIDAD_DIAS', 	$indice-1));	
	}

	$Std::Config::debugging_digikol->ShowOnDebug($function_name . 'Inserto la nueva info en la posicion ' . $indice . ' <br>');

	# INSERTO LOS VALORES PARA  EL COMPROBANTE IMPUTADO EN LA POSCION QUE LE CORRESPONDE
	my $o_fecha_partida 	= Std::Fecha->new($fecha_partida );
	$object->setPBProperty('id_sucursal',      		$indice, $id_sucursal);
	$object->setPBProperty('nombre_sucursal',  		$indice, $nombre_sucursal);
	$object->setPBProperty('COD_PROVEE',       		$indice, $cod_provee);
	$object->setPBProperty('NOMBRE_PROVEE',       	$indice, $nombre_provee);
	$object->setPBProperty('NOMBRE_BUQUE',			$indice, $nombre_buque);
	$object->setPBProperty('NRO_EXT_OPERACION',  	$indice, $nro_ext_operacion);
	$object->setPBProperty('FECHA_PARTIDA',   		$indice, $o_fecha_partida->getFecha('DB')); ## Agregarle 
	$object->setPBProperty('CANTIDAD_DIAS',     	$indice, $cantidad_dias); 

    return $errores;
}

sub mandoMailProveedores(){
	my $object			= shift;
    my $function_name = ".   mandoMailProveedores: ";
	
	my $sucursal_aux;

	if ($object->getPBMaxLine() == 0) {
		return ""; 
	}
	my $message1 =     "Estimados," 		. "<br>" . "<br>"
					. "Buenos días,"  	. "<br>" . "<br>"
					. "Adjunto al presente mail se detallan los buques que tenemos pendientes de liquidación"   . "<br>" . "<br>"
					. "En caso de que haya algún inconveniente, por favor informar al respecto y ante cualquier duda quedo a su disposición."
					. "<br>" . "<br>";
	my $message2 =    "";
					

					# . "Independent Ship Agents S.A." 				. "<br>"
					# . "Avenida del Libertador 602 - piso 4 " 		. "<br>"
					# . "C1001ABT  Buenos Aires - Argentina " 		. "<br>"
					# . "Phone: (54 11) 4819-4100 " 					. "<br>"
					# . "Fax: (54 11) 4819-4101 " 					. "<br>"
					# . "Email: disbursements\@isa-agents.com.ar " 	. "<br>"
					# . "Web Site: www.isa-agents.com.ar";

	my $message = ""; 
	# Armo la tabla con el contenido de los viajes
	my $table_html =""; 
	$table_html .= "<table border=\"1\" cellpadding=\"2\" cellspacing=\"2\" width=\"95%\">\n";		
	
	my $cod_provee_ant = $object->getPBProperty('COD_PROVEE', 1) ; 
	my $nom_provee_ant = $object->getPBProperty('NOMBRE_PROVEE', 1) ; 

	for ( my $i = 1;$i <= $object->getPBMaxLine(); $i++) 
	{
		# Valido si cambia de Proveedor 
		$Std::Config::debugging_digikol->ShowOnDebug($function_name . 'cod_provee_ant ' . $cod_provee_ant . ' <br>');
		$Std::Config::debugging_digikol->ShowOnDebug($function_name . 'cod_provee ' . $object->getPBProperty('COD_PROVEE', $i) . ' <br>');
		if ( $cod_provee_ant ne $object->getPBProperty('COD_PROVEE', $i) ) {
			$Std::Config::debugging_digikol->ShowOnDebug('SUCURSAL en mandoMailProveedores ' . $object->getPBProperty('id_sucursal', $i) . ' <br>');
			$sucursal_aux = Ope::Sucursal->new( $object->{'CONEXION'} , $object->getPBProperty('id_sucursal', $i) );
			# Si cambia el proveedor cierro la tabla y envio el mail 
			$table_html .= "</table>\n";
			$message2 .= "<br>"
						. "Muchas gracias, " 							  . "<br>" . "<br>" . "<br>" . "<br>"
						. "Disbursements Accounts"  					  . "<br>"
						. $sucursal_aux->getProperty('nombre_empresa')    . "<br>"
						. $sucursal_aux->getProperty('calle') 			  . "<br>"
						. $sucursal_aux->getProperty('estado_dir') . " - "  . $sucursal_aux->getProperty('nombre_pais') . "<br>"
						. "Phone: " . $sucursal_aux->getProperty('phone') . "<br>"
						. "Fax: " . $sucursal_aux->getProperty('fax')     . "<br>"
						. "Email: " . $sucursal_aux->getProperty('email') . "<br>"
						. "Web Site: " . $sucursal_aux->getProperty('web_site') . " ";
						
			$message    = $message1 
						. $table_html  
						. $message2 ; 
			$object->sentMail($nom_provee_ant
							, $message); 

			# Inicializo los valores de Codigo de Proveedor y Tabla
			$cod_provee_ant = $object->getPBProperty('COD_PROVEE', $i); 
			$nom_provee_ant = $object->getPBProperty('NOMBRE_PROVEE', $i) ; 
			$table_html = "<table border=\"1\" cellpadding=\"2\" cellspacing=\"2\" width=\"95%\">\n";		
		}
		
		# Agrego un nuevo Registro
		$table_html .= "  <tr>\n";
		$table_html .= "    <td>" . $object->getPBProperty('NOMBRE_BUQUE', $i) . "</td>\n";
		$table_html .= "    <td>" . $object->getPBProperty('FECHA_PARTIDA', $i) . "</td>\n";
		$table_html .= "    <td>" . $object->getPBProperty('CANTIDAD_DIAS', $i) . "</td>\n";
		$table_html .= "  </tr>\n";
	}
	$table_html .= "</table>\n";
	
	if (  $object->getPBMaxLine() ) 
	{
		$Std::Config::debugging_digikol->ShowOnDebug('getPBMaxLine:  ' .  $object->getPBMaxLine() . ' <br>');
		$sucursal_aux = Ope::Sucursal->new( $object->{'CONEXION'} , 
							$object->getPBProperty('id_sucursal', $object->getPBMaxLine()));
		$Std::Config::debugging_digikol->ShowOnDebug('NombreEmpresa en ProveedorBuque : --> ' . $sucursal_aux->getProperty('nombre_empresa') . ' <br>');
		$Std::Config::debugging_digikol->ShowOnDebug('calle en ProveedorBuque : -->' . $sucursal_aux->getProperty('calle') . ' <br>');
		$Std::Config::debugging_digikol->ShowOnDebug('estado_dir en ProveedorBuque : -->' . $sucursal_aux->getProperty('estado_dir') . ' <br>');
		$Std::Config::debugging_digikol->ShowOnDebug('nombrepais en ProveedorBuque : -->' . $sucursal_aux->getProperty('nombre_pais')  . ' <br>');
		$Std::Config::debugging_digikol->ShowOnDebug('fax en ProveedorBuque : -->' . $sucursal_aux->getProperty('fax') . ' <br>');
		$message2 .= "<br>"
				. "Muchas gracias, " 							  . "<br>" . "<br>" . "<br>" . "<br>"
				. "Disbursements Accounts"  					  . "<br>"
				. $sucursal_aux->getProperty('nombre_empresa')    . "<br>"
				. $sucursal_aux->getProperty('calle') 			  . "<br>"
				. $sucursal_aux->getProperty('estado_dir') . " - "  . $sucursal_aux->getProperty('nombre_pais') . "<br>"
				. "Phone: " . $sucursal_aux->getProperty('phone') . "<br>"
				. "Fax: " . $sucursal_aux->getProperty('fax')     . "<br>"
				. "Email: " . $sucursal_aux->getProperty('email') . "<br>"
				. "Web Site: " . $sucursal_aux->getProperty('web_site') . " ";
		$message   =  $message1 
				. $table_html  
				. $message2 ; 
		$object->sentMail($nom_provee_ant
					, $message); 
	}				

} 
sub sentMail(){
	my $object				= shift;
	my $cod_provee			= shift;
	my $message				= shift;
    my $function_name = ".   sentMail: ";

	$Std::Config::debugging_digikol->ShowOnDebug($function_name . 'cod_provee ' . $cod_provee . ' <br>');
	$Std::Config::debugging_digikol->ShowOnDebug($function_name . 'message ' 	. $message . ' <br>');

	my %mail = (
         from => 'disbursements@isa-agents.com.ar',
         to => 'disbursements@isa-agents.com.ar',
		 ##from => 'mmq@digikol.com.ar',
         ##cc => 'mmq@digikol.com.ar',
		 subject => 'Liquidaciones Pendientes Proveedor: ' . $cod_provee,
    );

	my $plain =""; 
	
	my $boundary = "====" . time() . "====";
	$mail{'content-type'} = "multipart/alternative; boundary=\"$boundary\"";

	$boundary = '--'.$boundary;
	
	$mail{body} = <<END_OF_BODY;
$boundary
Content-Type: text/plain; charset="iso-8859-1"
Content-Transfer-Encoding: quoted-printable

$plain

$boundary
Content-Type: text/html; charset="iso-8859-1"
Content-Transfer-Encoding: quoted-printable

<html>$message</html>
$boundary--
END_OF_BODY

	###$mail{Smtp} = 'isaglobal-ex01.isa-agents.com.ar';
	$mail{Smtp} = '10.32.2.4';
	###$mail{Smtp} = 'smpt.digikol.com.ar';
	sendmail(%mail) || print "Error: $Mail::Sendmail::error\n";

} 
1;
