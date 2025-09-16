#-----------------------------------------------------------------------------
# Nombre de la Clase: 	Solapas
# Ubicación:			Std
# Descripción: 			Genera una Barra de Solapas para Navegación
# Version:				1.00
# Fecha de Release:		01 de Septiembre de 2007
# Autor:				Diego Arcusin
#-----------------------------------------------------------------------------
# Métodos Disponibles
#-----------------------------------------------------------------------------
#	new: 		Descripción Método Constructor
#				Retorna:	Referencia al Objeto.
#
#-----------------------------------------------------------------------------
package Std::Solapas;

use strict;

use Std::Config;

sub new {
	my $class			= shift;
	
	my $object = {};

	bless $object, $class;

	$object->setproperty('name', 		'');

	$object->setproperty('cantsolapas', 0);
	
	return $object;
}

sub agregosolapa{
	my $object	= shift;
	my $texto	= shift;
	my $link	= shift;
	my $tipo	= shift;

	my $indicesolapa=$object->getproperty('cantsolapas') + 1;

	$object->setproperty('cantsolapas',$indicesolapa);

	$object->{$indicesolapa}->{'TEXTO'}=$texto;
	$object->{$indicesolapa}->{'LINK'} =$link;
	$object->{$indicesolapa}->{'TIPO'} =$tipo;

	return $object;
}

sub getproperty{
	my $object= shift;
	my $property= shift;
	
	return $object->{$property};
}

sub setproperty{
	my $object= shift;
	my $property= shift;
	my $valor= shift;

	$object->{$property}=$valor;
	
	return $object->{$property};
}

sub getEstilo{
	my $object= shift;
	my $numero= shift;

	my $retorno=$Std::Theme::EstiloSolapa;
	if ($object->{$numero}->{'TIPO'} eq "SELECTED")
		{$retorno=$Std::Theme::EstiloSolapaSelected;}
	
	return $retorno;
}

sub gethtml{
	my $object       = shift;

	my $txt_html = "";
	$txt_html .= "<div id=\"capasolapas\">\n";
	$txt_html .= "	<ul id=\"barrasolapas\">\n";

	for (my $x_indice=1;$x_indice<=$object->getproperty('cantsolapas');$x_indice++)
		{
			if ($object->{$x_indice}->{'TIPO'} eq "SELECTED")
				{$txt_html .= "<li><a href=\"#\" class=\"active\">" . $object->{$x_indice}->{'TEXTO'} . "</a></li>\n";}
			else
				{$txt_html .= "<li><a href=\"$object->{$x_indice}->{'LINK'}\">" . $object->{$x_indice}->{'TEXTO'} . "</a></li>\n";}
		}

   	$txt_html .= " </ul>\n";
   	$txt_html .= "</div>\n";

	return $txt_html;
}

1;
