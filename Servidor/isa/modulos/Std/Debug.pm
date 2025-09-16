#!C:\perl\bin\perl.exe -w 
##############################################################################
# Nombre de la Clase: 	Debug
# Ubicación:		DigikolStd
# Descripción: 		Administra el Display y el Trapping de Errores
# Version:		1.00
# Fecha de Release:	13 de Enero de 2007
# Autor:		Diego Arcusin
##############################################################################
package Std::Debug;

use strict;

sub new {
	my $class= shift;

	my $object = {};
	bless $object;

	$object->ShowOnDebug("Content-type: text/html\n\n");
	$object->ShowOnDebug("<b>Sistema en Modalidad de Debugging</b><br><br>\n\n");

	return  $object;
}

sub CheckError {
	my $object			= shift;	
	my $error_context 	= shift;
	my $error_message 	= shift;	

	# Si es Null Salgo..
	if (! $error_message ) {
		return;
	}
	
	my $txt  = "<br>" ;
	   $txt .= "Se ha producido un error irrecuperable.<br>";

	$object->ShowOnDebug("<br><br>" . $error_context);
	$object->ShowOnDebug("<br><br>" . $error_message);

	print "Content-type: text/html\n\n";
  	print $txt . "<br>\n";
  	exit 0;
}

sub ShowOnDebug {
	my $object	= shift;
    my $texto 	= shift;
	
    if ($Std::Config::DebugFlag eq "Y") {
      	print $texto . "\n";
    }
}

1;
