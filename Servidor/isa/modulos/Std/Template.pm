#!C:\perl\bin\perl.exe -w 
##############################################################################
# Nombre de la Clase: 	Template
# Ubicación:			Std
# Descripción: 			Realiza reemplazos en Plantillas prediseñadas
# Version:				1.00
# Fecha de Release:		11 de Noviembre de 2005
# Autor:				Diego Arcusin
##############################################################################
package Std::Template;

use strict;

sub new {
	my $class= shift;
	my $object = {};

	bless $object, $class;

	$object->{'RUTA'}='DEFAULT';
	$object->{'CAMPOS'}={};
	$object->{'IMPRIME'}=0;
	$object->{'SALIR'}=0;
	
	return  $object;
}

sub setruta {
	my $object = shift;
	$object->{'RUTA'} = shift;
		
	return  $object->{'RUTA'};
}

sub getruta {
	my $object = shift;
		
	return  $object->{'RUTA'};
}

sub setheaderhtml {
	my $object = shift;

	$object->{'HEADERHTML'} = shift;
		
	return  $object->{'HEADERHTML'};
}

sub getheaderhtml {
	my $object = shift;
		
	return  $object->{'HEADERHTML'};
}


sub getcampos {
	my $object = shift;
		
	return  $object->{'CAMPOS'};
}

sub setcampos {
	my $object = shift;
	$object->{'CAMPOS'} = shift;
		
	return  $object->{'CAMPOS'};
}

sub setimprime {
	my $object = shift;

	$object->{'IMPRIME'} = shift;
		
	return  $object->{'IMPRIME'};
}

sub getimprime {
	my $object = shift;

	return  $object->{'IMPRIME'};
}

sub setsalir {
	my $object = shift;

	$object->{'SALIR'} = shift;
		
	return  $object->{'SALIR'};
}

sub getsalir {
	my $object = shift;

	return  $object->{'SALIR'};
}

sub parsear{
	my $object = shift;
	my $pantalla="";
	
	if ($object->getheaderhtml())
		{$pantalla.="Content-type: text/html\n\n";}

	my $ruta=$object->getruta();
	my $campos=$object->getcampos();
	
	
	if (not (-e $ruta))
		{
		 my $error = Std::Error->new();
		 $error->titulo("Error al Abrir Template");
		 $error->cuerpo("Se ha producido un error al abrir el archivo de Template: $ruta");
		 $error->mostrar();
		}
		 
	open(FILETEMPLATE, "<$ruta") or die "Imposible abrir: $ruta" ;
	my @LINEASTEMPLATE = <FILETEMPLATE>;
	close(FILETEMPLATE);
					
	foreach my $linea (@LINEASTEMPLATE)
		{
		 foreach my $tag (keys %$campos)
		  	{ 
				my $tagaparsear=$Std::Config::parsingstring;
		  		$tagaparsear =~ s/TAG/$tag/ig;
		  		$linea =~ s/$tagaparsear/$campos->{$tag}/ig;
			}
			
		 $pantalla.= $linea;
		}

	if ($object->getimprime())
		{print $pantalla;}

	if ($object->getsalir())
		{exit 0;}

	return $pantalla;
}

1;