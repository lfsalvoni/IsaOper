#!C:\perl\bin\perl.exe -w 
#-----------------------------------------------------------------------------
# Nombre de la Clase: 	Errores
# Ubicación:			Std
# Descripción: 			Muestra los errores producidos
# Version:				1.00
# Fecha de Release:		11 de Noviembre de 2005
# Autor:				Diego Arcusin
#-----------------------------------------------------------------------------
# Métodos Disponibles
#-----------------------------------------------------------------------------
#	new: 		Descripción Método Constructor
#				Parámetros:	(Ninguno)
#				Retorna:	Referencia al Objeto.
#
#	template:	Descripción: Asigna o Retorna el Template dónde se displaya 
#							 el error.
#				Parámetros:	1- Opcional) Ruta del Template a asignar.	
#				Retorna:	Ruta del Parámetro asignado o 'DEFAULT'
#							'DEFAULT' Indica que se creará una pantalla HTML
#							on the fly.
#
#	titulo:		Descripción: Asigna o Retorna el Título de la pantalla dónde 
#							 se displayará el error.
#				Parámetros:	1- Opcional) String con el título a asignar.	
#				Retorna:	String asignado o texto default del título
#
#	cuerpo:		Descripción: Asigna o Retorna el Texto detallado con el error
#				Parámetros:	1- Opcional) String con el texto a asignar.	
#				Retorna:	String asignado o texto default del detalle
#
#	variables:	Descripción: Define si el método  mostrar, displaya 
#							 las variables del entorno.
#				Parámetros:	1- Opcional) 1 - Displaya Variables.												 
#										 0 - No Displaya Variables.
#										 El valor default es 0
#				Retorna:	Estado Actual
#
#	headerhtml:	Descripción: Define si el método  mostrar, displaya 
#							 el Header HTML Defautl.
#				Parámetros:	1- Opcional) 1 - Displaya Header.
#										 0 - No Displaya Header.
#										 El valor default es 1
#				Retorna:	Estado Actual
#
#	salir:		Descripción: Define si el método  mostrar, sale (exit) luego
#							 de mostrar la pantalla de error.
#				Parámetros:	1- Opcional) 1 - Sale.
#										 0 - No Sale.
#										 El valor default es 1
#				Retorna:	Estado Actual
#
#	mostrar		Descripción: Displaya el Error.
#				Parámetros:	(Ninguno)
#				Retorna:	(Nada)
#-----------------------------------------------------------------------------

package Std::Error;

use strict;

use CGI;
use Std::Config;
use CGI::Carp qw(fatalsToBrowser);

sub new {
	my $class= shift;
	my $object = {};

	bless $object, $class;

	$object->{'TEMPLATE'}='DEFAULT';
	$object->{'TITULO'}='Se ha producido un error.';
	$object->{'CUERPO'}='Se ha producido un error.';
	$object->{'VARIABLES'}=0;
	$object->{'HEADERHTML'}=1;
	$object->{'SALIR'}=1;
	
	return  $object;
}

sub template {
	my $object = shift;

	if (@_)
		{my $object->{'TEMPLATE'} = shift;}
		
	return  $object->{'TEMPLATE'};
}

sub titulo {
	my $object = shift;

	if (@_)
		{$object->{'TITULO'} = shift;}
		
	return  $object->{'TITULO'};
}

sub cuerpo {
	my $object = shift;

	if (@_)
		{$object->{'CUERPO'} = shift;}
		
	return  $object->{'CUERPO'};
}

sub variables {
	my $object = shift;

	if (@_)
		{$object->{'VARIABLES'} = shift;}
		
	return  $object->{'VARIABLES'};
}

sub headerhtml {
	my $object = shift;

	if (@_)
		{$object->{'HEADERHTML'} = shift;}
		
	return  $object->{'HEADERHTML'};
}

sub salir {
	my $object = shift;

	if (@_)
		{$object->{'SALIR'} = shift;}
		
	return  $object->{'SALIR'};
}


sub mostrar{
	my $object = shift;

	my $detalle=$object->cuerpo();
	
	if ($object->variables())
	  {
		$detalle.= "<br><br><b>Variables de Entorno</b><br><br><font size=1>\n";
		$detalle.= "CONTENT_LENGTH: $ENV{'CONTENT_LENGTH'}<br>\n";
		$detalle.= "CONTENT_TYPE: $ENV{'CONTENT_TYPE'}<br>\n";
		$detalle.= "DOCUMENT_ROOT: $ENV{'DOCUMENT_ROOT'}<br>\n";
		$detalle.= "GATEWAY_INTERFACE: $ENV{'GATEWAY_INTERFACE'}<br>\n";
		$detalle.= "HTTP_ACCEPT: $ENV{'HTTP_ACCEPT'}<br>\n";
		$detalle.= "HTTP_ACCEPT_ENCODING: $ENV{'HTTP_ACCEPT_ENCODING'}<br>\n";
		$detalle.= "HTTP_ACCEPT_LANGUAGE: $ENV{'HTTP_ACCEPT_LANGUAGE'}<br>\n";
		$detalle.= "HTTP_CONNECTION: $ENV{'HTTP_CONNECTION'}<br>\n";
		$detalle.= "HTTP_HOST: $ENV{'HTTP_HOST'}<br>\n";
		$detalle.= "HTTP_REFERER: $ENV{'HTTP_REFERER'}<br>\n";
		$detalle.= "HTTP_USER_AGENT: $ENV{'HTTP_USER_AGENT'}<br>\n";
		$detalle.= "PATH: $ENV{'PATH'}<br>\n";
		$detalle.= "QUERY_STRING: $ENV{'QUERY_STRING'}<br>\n";
		$detalle.= "REMOTE_ADDR: $ENV{'REMOTE_ADDR'}<br>\n";
		$detalle.= "REMOTE_PORT: $ENV{'REMOTE_PORT'}<br>\n";
		$detalle.= "REQUEST_METHOD: $ENV{'REQUEST_METHOD'}<br>\n";
		$detalle.= "REQUEST_URI: $ENV{'REQUEST_URL'}<br>\n";
		$detalle.= "SCRIPT_FILENAME: $ENV{'SCRIPT_FILENAME'}<br>\n";
		$detalle.= "SCRIPT_NAME: $ENV{'SCRIPT_NAME'}<br>\n";
		$detalle.= "SERVER_ADDR: $ENV{'SERVER_ADDR'}<br>\n";
		$detalle.= "SERVER_ADMIN: $ENV{'SERVER_ADMIN'}<br>\n";
		$detalle.= "SERVER_NAME: $ENV{'SERVER_NAME'}<br>\n";
		$detalle.= "SERVER_PORT: $ENV{'SERVER_PORT'}<br>\n";
		$detalle.= "SERVER_PROTOCOL: $ENV{'SERVER_PROTOCOL'}<br>\n";
		$detalle.= "SERVER_SIGNATURE: $ENV{'SERVER_SIGNATURE'}<br>\n";
	    $detalle.= "SERVER_SOFTWARE: $ENV{'SERVER_SOFTWARE'}<br>\n";
		$detalle.= "UNIQUE_ID: $ENV{'UNIQUE_ID'}<br><br></font>\n";
	  }
	
	if ($object->headerhtml())
		{print "Content-type: text/html\n\n";}

	my $ruta=$object->template();
	
	if ($ruta eq 'DEFAULT' || (not (test( -f $ruta))))
		{
			if (($Std::Config::templatedefault) && (test( -f $Std::Config::templatedefault)))
		 		{$ruta = $Std::Config::templatedefault;}
		 	else
		 		{$ruta = "HTML";}
		}

	if ($ruta eq "HTML")
		{
			print "<HTML><BODY>\n";
			print "<h3>$object->{'TITULO'}<h3>\n";
			print "$detalle\n";
			print "</BODY></HTML>\n";
		}
	else
		{
			open(FILEERROR, "<$ruta") or die "Imposible abrir: $ruta" ;
			my @LINEASERROR = <FILEERROR>;
			close(FILEERROR);

			my $tagtitulo=$Std::Config::parsingstring;
			$tagtitulo =~ s/TAG/TITULO/ig;
			
			my $tagcuerpo=$Std::Config::parsingstring;
			$tagcuerpo =~ s/TAG/CUERPO/ig;
							
			foreach my $linea (@LINEASERROR)
				{
					$linea =~ s/$tagtitulo/$object->titulo()/ig;
					$linea =~ s/$tagcuerpo/$detalle/ig;
					
					print $linea;
				}
	}			
	
	if ($object->salir())
		{exit 0;}
}

1;
