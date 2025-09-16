#!/usr/bin/perl
##############################################################################
# Nombre Clase: 	Drafts
# Ubicación:		igo
# Descripción: 		Adm. de informacion de calados
#
# Version:				1.00
# Fecha de Release:		04/02/2025
# Autor:				Martha Quinteros
##############################################################################
package igo::Drafts;

use strict;

sub new {
	my $class        	= shift;
	my $conexion     	= shift;

	my $object = {};

	bless $object, $class;
	$object->setProperty( 'CONEXION', $conexion );
	$object->setProperty('DB_SCHEMA', 'ISAPRODB01.dbo.');

	$object->setProperty( 'errores',	 	0);
	$object->setProperty( 'txt_errores',	'');

	$object->setProperty( 'traces',	'');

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

sub getInfoDailyDraftBerths {
	my $object = shift;
	my $date   = shift;
	
	$Std::Config::debugging_digikol->ShowOnDebug("<br>Drafts.pm --> getInfoDailyDraftBerths --> br>");
	
	#### Recalculo el item para otras paradas si las hubiese. 
	my $txtconsulta = " SELECT  bd.date, p.id as IdPort, p.Name as Port, p.idOffice as Oficina, 
							 p.Upriver, t.Id as IdTerminal, t.Name as Terminal, t.Shortname as TerminalShortname ,
							 b.Id as Idberth, b.Name as Berth, b.Shortname as BerthShortname, bd.SailingDraft, 
							 d.Characteristic, d.Orders ";
	 $txtconsulta  .= "FROM " . $object->getProperty('DB_SCHEMA') . "BerthDrafts bd ";
	 $txtconsulta  .= "	INNER JOIN " . $object->getProperty('DB_SCHEMA') . "BerthDispositions d on bd.idBerthDisposition = d.id ";
	 $txtconsulta  .= "	LEFT  JOIN " . $object->getProperty('DB_SCHEMA') . "Berths b on d.IdBerth = b.Id and b.status = 1 ";
     $txtconsulta  .= "	LEFT  JOIN " . $object->getProperty('DB_SCHEMA') . "Terminals t  on d.IdTerminal = t.Id and t.Status = 1 ";
	 $txtconsulta  .= "	LEFT  JOIN " . $object->getProperty('DB_SCHEMA') . "Port p on t.IdPort = p.Id ";
	 $txtconsulta  .= " WHERE bd.date = convert (date, getdate())";
	 my $queryDrafts= Std::Query->new($object->{'CONEXION'});
	$queryDrafts->querymultiple($txtconsulta);

	my $arregloDrafts	= $queryDrafts->getfilas();
	my $cantDrafts   	= $queryDrafts->getcantfilas();

	
	return ( $arregloDrafts, $cantDrafts);
}


1;