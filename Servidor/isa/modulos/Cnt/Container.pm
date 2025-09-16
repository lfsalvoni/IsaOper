 #!/usr/bin/perl
##############################################################################
# Nombre Clase: 	Container
# Ubicación:		Cnt
# Descripción: 		Administra Contenedores
#
# Version:				1.00
# Fecha de Release:		11/12/2009
# Autor:				Martha Quinteros
##############################################################################
package Cnt::Container;
use strict;
use Std::Solapas;
use Cnt::Config;
use Std::Config;
use Std::Fecha;


sub new {
	my $class        = shift;
	my $conexion     = shift;
	my $id_container = shift;

	my $object = {};

	bless $object, $class;
	$object->setProperty( 'CONEXION', $conexion );

	if ( $id_container ne "" ) {
		$object->getInfoContainer($id_container);
		
	}
	else {
		$object->inicializoContainer();
	}

	return $object;
}

sub getInfoContainer {
	my $object       = shift;
	my $id_container = shift;

	my $query      = Std::Query->new( $object->{'CONEXION'} );
	my $query_stmt = "";
	$query_stmt = "SELECT  ";
	$query_stmt .= "    id_container, ";
	$query_stmt .= "    id_type, ";
	$query_stmt .= "    id_owner, ";
	$query_stmt .= "    tipo_owner, ";
	$query_stmt .= "    act_estado, ";
	$query_stmt .= "    act_cargo, ";
	$query_stmt .= "    ce.desc_estado, ";
	$query_stmt .= "    act_mov	";
	$query_stmt .= " FROM cnt_containers c LEFT JOIN  cnt_estados_containers ce ON c.act_estado = ce.id_estado";
	$query_stmt .= " WHERE id_container = '" . $id_container . "' ";
	my $query_rec = $query->queryrecord($query_stmt);

	#=======================================
	# Asigno Datos al resto de los campos
	#=======================================
	$object->setProperty( 'id_container',   $query_rec->{'id_container'} );
	$object->setProperty( 'id_type', 		$query_rec->{'id_type'} );
	$object->setProperty( 'id_owner', 		$query_rec->{'id_owner'} );
	$object->setProperty( 'tipo_owner', 	$query_rec->{'tipo_owner'} );
	$object->setProperty( 'act_estado',		$query_rec->{'act_estado'} );
	$object->setProperty( 'act_cargo',		$query_rec->{'act_cargo'} );
	$object->setProperty( 'desc_estado',	$query_rec->{'desc_estado'} );
	$object->setProperty( 'act_mov', 		$query_rec->{'act_mov'} );
	
	return 1;
}

sub existeContainer {

	my $object 	= shift;
	
	my $queryst="";
	my $query      = Std::Query->new( $object->{'CONEXION'} );
	my $result = "";
	my $existe_rec;

	
	if ( $object->getProperty('id_container') ne ""  ){
		$queryst.="SELECT 'Y' existe ";
		$queryst.=" FROM ";
		$queryst.="  cnt_containers ";
		$queryst.=" WHERE id_container	 = '" . $object->getProperty('id_container') . "' ";
		$existe_rec 			= $query->queryrecord($queryst);
		
		if ( !$existe_rec->{'existe'})
		{
			return 'N';
		}	
	}else{
		return  'N';
	}
	
	return $existe_rec->{'existe'} ;

}

sub graboContainer {
	my $object = shift;

	
	#=======================================
	# Grabo Container
	#=======================================
	my $query       = Std::Query->new( $object->{'CONEXION'} );
	my $txtconsulta = "";
	$txtconsulta .= "INSERT INTO cnt_containers ( ";
	$txtconsulta .= "   id_container, ";
	$txtconsulta .= "   id_type, ";
	$txtconsulta .= "   id_owner, ";
	$txtconsulta .= "   tipo_owner, ";
	$txtconsulta .= "   act_cargo, ";
	$txtconsulta .= "   act_estado, ";
	$txtconsulta .= "   act_mov ";
	$txtconsulta .= ") VALUES ( ";
	$txtconsulta .= "   '" . $object->getProperty('id_container') 	. "' ,";
	$txtconsulta .= "   " . $object->getProperty('id_type') 		. " ,";
	$txtconsulta .= "    " . $object->getProperty('id_owner') 		. " ,";
	$txtconsulta .= "   '" . $object->getProperty('tipo_owner') 	. "' ,";
	$txtconsulta .= "   " . $object->getProperty('act_cargo') 		. " ,";
	$txtconsulta .= "   " . $object->getProperty('act_estado') 		. ",";
	$txtconsulta .= "   '" . $object->getProperty('act_mov') 		. "' ";
	$txtconsulta .= " ) ";

	##$Std::Config::debugging_digikol->ShowOnDebug('Inserto contenedor : ' . $txtconsulta . " --- "  . '<br>');
	return $query->ejecutatran($txtconsulta);

	#=======================================
	# Grabo el nuevo Mov del Container
	#=======================================
	#$object->GraboMovContainer('NEW');
}

sub update {
	my $object = shift;

	
	#=======================================
	# Grabo Container
	#=======================================
	my $query       = Std::Query->new( $object->{'CONEXION'} );
	my $txtconsulta = "";
	$txtconsulta .= "UPDATE cnt_containers  ";
	$txtconsulta .= " SET act_cargo 	=   " . $object->getProperty('act_cargo') 		. " , ";
	if ( $object->getProperty('act_estado') )
		{$txtconsulta .= "   act_estado 		= " . $object->getProperty('act_estado') 	. ", ";}
	$txtconsulta .= "   act_mov			= '" . $object->getProperty('act_mov') 		. "' ";
	$txtconsulta .= "WHERE  ";
	$txtconsulta .= "   id_container = '" . $object->getProperty('id_container') 	. "' ";
	$Std::Config::debugging_digikol->ShowOnDebug('Update : ' . $txtconsulta . " --- "  . '<br>');
	return $query->ejecutatran($txtconsulta);
	
}

sub getCodCarga {
	my $object 			= shift;
	my $tz_carga_code	= shift;
	
	my $queryst="";
	my $query      = Std::Query->new( $object->{'CONEXION'} );
	my $result = "";
	my $existe_rec;

	$queryst.="SELECT id_cargo ";
	$queryst.=" FROM ";
	$queryst.="  cnt_containers_cargo ";
	$queryst.=" WHERE tz_cargo_code	 = '" . $tz_carga_code . "' ";
	
	$existe_rec 			= $query->queryrecord($queryst);
	
	if ( !$existe_rec->{'id_cargo'})  ## Si el código de carga no está cargado en la tabla, le asigno por default uno generico
			{return $Cnt::Config::id_cargo_generico;}
	return $existe_rec->{'id_cargo'} ;
}

sub getCodTipo {
	my $object 		= shift;
	my $tipo		= shift;
	
	my $queryst="";
	my $query      = Std::Query->new( $object->{'CONEXION'} );
	my $result = "";
	my $existe_rec;

	$queryst.="SELECT id_type ";
	$queryst.=" FROM ";
	$queryst.="  cnt_containers_types ";
	$queryst.=" WHERE iso_code	 = '" . $tipo . "' ";
	
	$existe_rec 			= $query->queryrecord($queryst);
	
	if ( !$existe_rec->{'id_type'} )
		{ return $Cnt::Config::id_type_generico;}
	return $existe_rec->{'id_type'} ;

}
sub getCodEstado {
	my $object 			= shift;
	my $id_estado		= shift;
	my $desc_estado		= shift;
	
	my $queryst="";
	my $query      = Std::Query->new( $object->{'CONEXION'} );
	my $result = "";
	my $existe_rec;

	if ( $id_estado eq 'OS' ) {
		$id_estado = $id_estado . " " . $desc_estado
	}	
	
	$queryst.="SELECT id_estado ";
	$queryst.=" FROM ";
	$queryst.="  cnt_estados_containers ";
	$queryst.=" WHERE desc_estado	 = '" . $id_estado . "' ";
	
	$existe_rec 			= $query->queryrecord($queryst);
	
	if ( !$existe_rec->{'id_estado'} )
	{ 
		return $Cnt::Config::id_estado_generico;  ## Estado para los casos en que no se informa si estado.
	}
	return $existe_rec->{'id_estado'} ;

}

sub getDescripcionEstado {
	my $object 			= shift;
	my $id_estado		= shift;
	
	
	
	my $query      = Std::Query->new( $object->{'CONEXION'} );
	my $existe_rec;

	my $queryst	 = "";	
	$queryst	.="SELECT desc_estado ";
	$queryst	.=" FROM ";
	$queryst	.="  cnt_estados_containers ";
	$queryst	.=" WHERE id_estado	 = '" . $id_estado . "' ";
	
	$existe_rec 			= $query->queryrecord($queryst);
	
	if ( !$existe_rec->{'desc_estado'} )
	{ 
		return "N/I";  ## Estado para los casos en que no se informa si estado.
	}
	return $existe_rec->{'desc_estado'} ;

}

sub ObtengoUltimoMov {
	my $object    	= shift;
	my $tipo_mov	= shift;
	
	my $query       = Std::Query->new( $object->{'CONEXION'} );
	my $queryst = "";
	$queryst.=" SELECT convert(char(10), mc.fecha_mov, 103) as fecha_mov, mc.tipo_mov, cmov.mov_code, mc.nro_mov";
	$queryst.=" FROM cnt_mov_containers_cab  mc 
						left join cnt_cod_movimientos cmov on ( mc.tipo_mov = cmov.tipo_mov and cmov.load_mode = 'A')
				, cnt_mov_containers_det md ";
	$queryst.=" WHERE mc.nro_mov		= md.nro_mov ";
	$queryst.=" AND md.id_container	= '" . $object->getProperty('id_container') . "' "; 

	### Para traer el ultimo movimiento de un tipo particular.......
	if ( $tipo_mov ){
		$queryst.=" AND mc.tipo_mov	= '" . $tipo_mov . "' "; 
	}	
	$queryst.=" ORDER BY mc.nro_mov desc, fecha_mov desc";
    
	$Std::Config::debugging_digikol->ShowOnDebug('query para sacar el ultimo mov. : ' . $queryst . '  <br>');                         
	$query->querymultiple($queryst);
	my $arreglomovimientos	= $query->getfilas();		   
	my $cantmovimientos		= $query->getcantfilas();
	
	$Std::Config::debugging_digikol->ShowOnDebug('ULTIMO MOV : ' . $arreglomovimientos->[0]{'tipo_mov'} . '  <br>'); 
	return $arreglomovimientos->[0]{'tipo_mov'}
	     , $arreglomovimientos->[0]{'mov_code'}
		 , $arreglomovimientos->[0]{'nro_mov'}
		 , $arreglomovimientos->[0]{'fecha_mov'}
		 ;
 }
 
 sub ObtengoUltimoMovGeneral {
	my $object    	= shift;
	my $tipo_mov	= shift;

	my $query       = Std::Query->new( $object->{'CONEXION'} );
	my $queryst = "";
	$queryst.=" SELECT convert(char(10), mc.fecha_mov, 103) as fecha_mov, mc.tipo_mov, cmov.mov_code, mc.nro_mov, md.cod_autorizacion ";
	$queryst.=" FROM cnt_mov_containers_cab  mc 
						left join cnt_cod_movimientos cmov on ( mc.tipo_mov = cmov.tipo_mov )
				, cnt_mov_containers_det md ";
	$queryst.=" WHERE mc.nro_mov		= md.nro_mov ";
	$queryst.=" AND md.id_container	= '" . $object->getProperty('id_container') . "' "; 

	### Para traer el ultimo movimiento de un tipo particular.......
	if ( $tipo_mov ){
		$queryst.=" AND mc.tipo_mov	= '" . $tipo_mov . "' "; 
	}	
	##$queryst.=" ORDER BY mc.nro_mov desc, fecha_mov desc";
    $queryst.=" ORDER BY mc.fecha_mov desc ";
	
	$Std::Config::debugging_digikol->ShowOnDebug('query para sacar el ultimo mov. : ' . $queryst . '  <br>');                         
	$query->querymultiple($queryst);
	my $arreglomovimientos	= $query->getfilas();		   
	my $cantmovimientos		= $query->getcantfilas();
	
	$Std::Config::debugging_digikol->ShowOnDebug('ULTIMO MOV : ' . $arreglomovimientos->[0]{'tipo_mov'} . '  <br>'); 
	return $arreglomovimientos->[0]{'tipo_mov'}
	     , $arreglomovimientos->[0]{'mov_code'}
		 , $arreglomovimientos->[0]{'nro_mov'}
		 , $arreglomovimientos->[0]{'fecha_mov'}
		 , $arreglomovimientos->[0]{'cod_autorizacion'}
		 ;
 }
 
sub ObtengoFechaMovTipo{
	
	my $object    	= shift;
	my $tipo_mov	= shift;
	
	my $query       = Std::Query->new( $object->{'CONEXION'} );
	my $fechaaux	= Std::Fecha->new();
	my $queryst = "";
	$queryst.=" SELECT  mc.fecha_mov, ";
	$queryst.= " convert(char(10), md.fecha_ingreso, 103) as fecha_ingreso ";
	$queryst.=" FROM cnt_mov_containers_cab  mc, cnt_mov_containers_det md ";
	$queryst.=" WHERE mc.nro_mov		= md.nro_mov ";
	$queryst.=" AND md.id_container	= '" . $object->getProperty('id_container') . "' "; 
	$queryst.=" AND mc.tipo_mov		= '" . $tipo_mov . "' "; 
	$queryst.=" ORDER BY mc.fecha_mov desc ";
    
	$Std::Config::debugging_digikol->ShowOnDebug('query para fecha de un mov. de un tipo. : ' . $queryst . '  <br>');                         
	$query->querymultiple($queryst);
	my $arreglomovimientos	= $query->getfilas();		   
	my $cantmovimientos		= $query->getcantfilas();
	
	$Std::Config::debugging_digikol->ShowOnDebug('ULTIMO MOV : ' . $arreglomovimientos->[0]{'fecha_ingreso'} . '  <br>'); 
	return $arreglomovimientos->[0]{'fecha_ingreso'};
}

sub ObtengoBooking{
	
	my $object    	= shift;
	
	my $query       = Std::Query->new( $object->{'CONEXION'} );
	my $fechaaux	= Std::Fecha->new();
	my $queryst = "";
	$queryst.=" SELECT  mc.fecha_mov, ";
	$queryst.= " booking ";
	$queryst.=" FROM cnt_mov_containers_cab  mc, cnt_mov_containers_det md ";
	$queryst.=" WHERE mc.nro_mov		= md.nro_mov ";
	$queryst.=" AND md.id_container	= '" . $object->getProperty('id_container') . "' "; 
	$queryst.=" AND mc.tipo_mov		= 'OUT_MTY_OK' "; 
	$queryst.=" ORDER BY mc.fecha_mov desc ";
    
	$Std::Config::debugging_digikol->ShowOnDebug('query para obtener un booking de contenedor : ' . $queryst . '  <br>');                         
	$query->querymultiple($queryst);
	my $arreglomovimientos	= $query->getfilas();		   
	my $cantmovimientos		= $query->getcantfilas();
	
	$Std::Config::debugging_digikol->ShowOnDebug('Booking : ' . $arreglomovimientos->[0]{'booking'} . '  <br>'); 
	return $arreglomovimientos->[0]{'booking'};
}

	
sub getFechaIngresoPrimerMov {
	my $object    	= shift;
		
	my $query       = Std::Query->new( $object->{'CONEXION'} );
	my $fechaaux	= Std::Fecha->new();
	my $queryst = "";
	$queryst.=" SELECT  mc.fecha_mov, ";
	$queryst.= " convert(char(10), isnull(md.fecha_ingreso ,  mc.fecha_mov), 103) as fecha_ingreso ";
	$queryst.=" FROM cnt_mov_containers_cab  mc, cnt_mov_containers_det md ";
	$queryst.=" WHERE mc.nro_mov		= md.nro_mov ";
	$queryst.=" AND md.id_container	= '" . $object->getProperty('id_container') . "' "; 
	$queryst.=" ORDER BY isnull(md.fecha_ingreso ,  mc.fecha_mov) asc";
    
	$Std::Config::debugging_digikol->ShowOnDebug('query para fecha de un mov. de un tipo. : ' . $queryst . '  <br>');                         
	$query->querymultiple($queryst);
	my $arreglomovimientos	= $query->getfilas();		   
	my $cantmovimientos		= $query->getcantfilas();
	
	$Std::Config::debugging_digikol->ShowOnDebug('Prim. Fecha ingreso : ' . $arreglomovimientos->[0]{'fecha_ingreso'} . '  <br>'); 
	return $arreglomovimientos->[0]{'fecha_ingreso'};
}

	
sub inicializoContainer {
	my $object = shift;

	$object->setProperty( 'id_container',      	'' );
	$object->setProperty( 'id_owner',          	'' );
	$object->setProperty( 'id_type', 			'' );
	$object->setProperty( 'tipo_owner',  		'' );
	$object->setProperty( 'act_cargo',  		'' );
	$object->setProperty( 'act_estado',  		'' );
	$object->setProperty( 'act_mov',    		'NEW' );
	#$object->getDescMovContainer('NEW') ;

	return 1;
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


sub getBotonera() {
	my $object 		= shift;
	my $tipo 		= shift;
	my $es_popup	= shift;
	my $arreglomov	= shift;

	my $txt_botonera="";

	### Seteo imagen para el boton Editar cotización
	my $tagimgedit 	= Std::HTMLObject->new();
	$tagimgedit->setproperty('tipo','img');
	$tagimgedit->setproperty('name','img_edit');
	$tagimgedit->setproperty('alt','Editar Contenedor');

	### Seteo imagen para el boton Editar Inhabilitado
	my $tagimgeditinhab 	= Std::HTMLObject->new();
	$tagimgeditinhab->setproperty('tipo','img');
	$tagimgeditinhab->setproperty('name','img_edit');
	$tagimgeditinhab->setproperty('alt','No se puede editar el contenedor');

	### Seteo imagen para el boton Ver o Consultar
	my $tagimgview	= Std::HTMLObject->new();
	$tagimgview->setproperty('tipo','img');
	$tagimgview->setproperty('name','img_view');
	if ($tipo eq "GRANDE")
		{$tagimgview->setproperty('alt','Consulta de Contenedores');}
	else
		{$tagimgview->setproperty('alt','Ver contenedor');}

	### Seteo imagen para el boton Eliminar
	my $tagimgdelete	= Std::HTMLObject->new();
	$tagimgdelete->setproperty('tipo','img');
	$tagimgdelete->setproperty('name','img_delete');
	$tagimgdelete->setproperty('alt','Eliminar contenedor');

	### Seteo imagen para el boton Eliminar Inhabilitado
	my $tagimgdeleteinhab	= Std::HTMLObject->new();
	$tagimgdeleteinhab->setproperty('tipo','img');
	$tagimgdeleteinhab->setproperty('name','img_delete');
	$tagimgdeleteinhab->setproperty('alt','No se puede eliminar El contenedor');

	### Seteo imagen para el boton Agregar Movimiento
	my $tagimgsubmitir	= Std::HTMLObject->new();
	$tagimgsubmitir->setproperty('tipo','img');
	$tagimgsubmitir->setproperty('name','img_addmovcontainer');
	$tagimgsubmitir->setproperty('alt','Agregar Movimiento');

	### Seteo imagen para el boton  Agregar movimiento Inhabilitado
	my $tagimgsubmitirinhab	= Std::HTMLObject->new();
	$tagimgsubmitirinhab->setproperty('tipo','img');
	$tagimgsubmitirinhab->setproperty('name','img_addmovcontainerinahb');
	$tagimgsubmitirinhab->setproperty('alt','No se puede agregar Movimiento');

	### Seteo imagen para el boton Listar Movimientos
	my $tagimgnominar	= Std::HTMLObject->new();
	$tagimgnominar->setproperty('tipo','img');
	$tagimgnominar->setproperty('name','img_lismovcontainer');
	$tagimgnominar->setproperty('alt','Listar Movimientos del contenedor');

	### Seteo imagen para el boton listar Movimientos Inhabilitado
	my $tagimgnominarinhab	= Std::HTMLObject->new();
	$tagimgnominarinhab->setproperty('tipo','img');
	$tagimgnominarinhab->setproperty('name','img_lismovcontainerinhab');
	$tagimgnominarinhab->setproperty('alt','No se puede listar movimientos de este contenedor');

	my $atributos=undef;
	if ($tipo eq "GRANDE")
		{
			$atributos->{'height'}='25';
			$atributos->{'border'}='0';

			$tagimgedit->setproperty('src',$Std::Theme::botoneditargde);
			$tagimgeditinhab->setproperty('src',$Std::Theme::botoneditargdeinhab);
			$tagimgview->setproperty('src',$Std::Theme::botonconsultargde);
			$tagimgdelete->setproperty('src',$Std::Theme::botoneliminargde);
			$tagimgdeleteinhab->setproperty('src',$Std::Theme::botoneliminargdeinhab);
			$tagimgnominar->setproperty('src',$Std::Theme::botonnominargde);
			$tagimgnominarinhab->setproperty('src',$Std::Theme::botonnominargdeinhab);
			$tagimgsubmitir->setproperty('src',$Std::Theme::botonsubmitirgde);
			$tagimgsubmitirinhab->setproperty('src',$Std::Theme::botonsubmitirgdeinhab);
			
		}
	else
		{
			$atributos->{'height'}='25';
			$atributos->{'border'}='0';

			$tagimgedit->setproperty('src',$Std::Theme::botoneditar);
			$tagimgeditinhab->setproperty('src',$Std::Theme::botoneditarinhab);
			$tagimgview->setproperty('src',$Std::Theme::botonconsultar);
			$tagimgdelete->setproperty('src',$Std::Theme::botoneliminar);
			$tagimgdeleteinhab->setproperty('src',$Std::Theme::botoneliminarinhab);
			$tagimgnominar->setproperty('src',$Std::Theme::botonnominar);
			$tagimgnominarinhab->setproperty('src',$Std::Theme::botonnominarinhab);
			$tagimgsubmitir->setproperty('src',$Std::Theme::botonsubmitir);
			$tagimgsubmitirinhab->setproperty('src',$Std::Theme::botonsubmitirinhab);
			
		}

	$tagimgedit->setproperty('atributos',$atributos);
	$tagimgeditinhab->setproperty('atributos',$atributos);
	$tagimgview->setproperty('atributos',$atributos);
	$tagimgdelete->setproperty('atributos',$atributos);
	$tagimgdeleteinhab->setproperty('atributos',$atributos);
	$tagimgnominar->setproperty('atributos',$atributos);
	$tagimgnominarinhab->setproperty('atributos',$atributos);
	$tagimgsubmitir->setproperty('atributos',$atributos);
	$tagimgsubmitirinhab->setproperty('atributos',$atributos);
	
	$txt_botonera.="<table width=\"50\" border=\"0\" cellspacing=\"0\" cellpadding=\"0\" align=\"center\">\n";
	$txt_botonera.="	<tr>\n";

	# Armo celda de Visualizacion
	my $linktag = Std::HTMLObject->new();
	$linktag->setproperty('tipo', 'link');
	$linktag->setproperty('name', 'linkview');
	if ($tipo eq "GRANDE")
		{$linktag->setproperty('href', $Cnt::Config::cgiliscontenedores);}
	else
		{$linktag->setproperty('href', $Cnt::Config::cgiabmcontenedores . "?action=view&id=" . $object->getProperty('id_container'));}
	$linktag->setproperty('content',$tagimgview->gethtml());
	my $atributos=undef;
	$linktag->setproperty('atributos',$atributos);

	my $tag = Std::HTMLObject->new();
	$tag->setproperty('tipo','celda');
	$tag->setproperty('name','ver');
	$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTexto);
	$tag->setproperty('content',$linktag->gethtml());
	my $atributos=undef;
	$tag->setproperty('atributos',$atributos);
	$txt_botonera.=$tag->gethtml();

	
	# Armo celda de Nominación (Solo si ya fue proformada.)
	my $linktag = Std::HTMLObject->new();
	$linktag->setproperty('tipo', 'link');
	$linktag->setproperty('name', 'linklismov');
	$linktag->setproperty('href', $Cnt::Config::cgilismovimientos . "?action=listar&id_cont=" . $object->getProperty('id_container'));
	$linktag->setproperty('content',$tagimgnominar->gethtml());
	my $atributos=undef;
	$linktag->setproperty('atributos',$atributos);

	my $tag = Std::HTMLObject->new();
	$tag->setproperty('tipo','celda');
	$tag->setproperty('name','listarMovs');
	$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTexto);
	$tag->setproperty('content',$linktag->gethtml());
	my $atributos=undef;
	$tag->setproperty('atributos',$atributos);
	$txt_botonera.=$tag->gethtml();

	# Armo celda de Agregar movimientos al contenedor
	my $linktag = Std::HTMLObject->new();
	$linktag->setproperty('tipo', 'link');
	$linktag->setproperty('name', 'linkaddmov');
	$linktag->setproperty('href', $Ope::Config::cgiabmcontainers . "?action=addmov&id=" . $object->getProperty('id_container'));
	$linktag->setproperty('content',$tagimgsubmitir->gethtml());
	my $atributos=undef;
	$linktag->setproperty('atributos',$atributos);

	my $tag = Std::HTMLObject->new();
	$tag->setproperty('tipo','celda');
	$tag->setproperty('name','AgregarMovimiento');
	$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTexto);
	my $atributos=undef;
	$tag->setproperty('atributos',$atributos);
	$txt_botonera.=$tag->gethtml();

	
	# Armo celda de Edición (Solo si está en etapa de Cotización) y es la botonera grande
	if ($tipo eq "GRANDE")
		{
			my $linktag = Std::HTMLObject->new();
			$linktag->setproperty('tipo', 'link');
			$linktag->setproperty('name', 'linkeditar');
			$linktag->setproperty('href', $Cnt::Config::cgiabmcontainers . "?action=edit&id=" . $object->getProperty('id_container'));
			$linktag->setproperty('content',$tagimgedit->gethtml());
			my $atributos=undef;
			$linktag->setproperty('atributos',$atributos);

			my $tag = Std::HTMLObject->new();
			$tag->setproperty('tipo','celda');
			$tag->setproperty('name','editar');
			$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTexto);
			$tag->setproperty('content',$linktag->gethtml());
			my $atributos=undef;
			$tag->setproperty('atributos',$atributos);
			$txt_botonera.=$tag->gethtml();
	}
	$Std::Config::debugging_digikol->ShowOnDebug('tipoMov Botonera : ' . $arreglomov->[0]{'tipo_mov'} . " --- "  . '<br>');
	if($es_popup eq 'popup') {
		if ( $arreglomov->[0]{'tipo_mov'} eq 'DAM_PEDAUT'){
			$txt_botonera.="  <td><a href=\"javascript:SeleccionoDelHelpMovimientos('" . 
						$object->getProperty('id_container') . "','" . 
						$object->getProperty('desc_estado')  . "','" . 
						$arreglomov->[0]{'id_depot'} . "','" . 
						$arreglomov->[0]{'value_real'}  . "','" . 
						$arreglomov->[0]{'value_usd'}  . "','" . 
						$arreglomov->[0]{'remarks'}  . "');\"><img src=\"" 
						. $Seg::Config::botondevolver . "\" height=\"25\" border=\"0\" alt=\"Seleccionar y Volver\"></a></td>\n";
		}else{				
			$txt_botonera.="  <td><a href=\"javascript:SeleccionoDelHelp('" . $object->getProperty('id_container') . "','" . $object->getProperty('desc_estado') . "');\"><img src=\"" 
						. $Seg::Config::botondevolver . "\" height=\"25\" border=\"0\" alt=\"Seleccionar y Volver\"></a></td>\n";				
		}				
	 }
		
	# Armo celda de Eliminación (VERIFICAR QUE SOLO SE PUEDA BORRAR SI NO TIENE MOVIMIENTOS )
	my $linktag = Std::HTMLObject->new();
	$linktag->setproperty('tipo', 'link');
	$linktag->setproperty('name', 'linkdelete');
	$linktag->setproperty('href', "javascript:elimina('eliminar Contenedor','" . $Cnt::Config::cgiabmcontainers . "?action=delete&id=" . $object->getProperty('id_container') . "');");
	$linktag->setproperty('content',$tagimgdelete->gethtml());
	my $atributos=undef;
	$linktag->setproperty('atributos',$atributos);

	my $tag = Std::HTMLObject->new();
	$tag->setproperty('tipo','celda');
	$tag->setproperty('name','delete');
	$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTexto);
	my $atributos=undef;
	$tag->setproperty('atributos',$atributos);
	$txt_botonera.=$tag->gethtml();

	$txt_botonera.="	</tr>\n";
	$txt_botonera.="</table>\n";

	return $txt_botonera;
}

sub armocomboTipoContenedor {
	my $object			= shift;
	my $campo_tipo		= shift;
	my $tipo_selected 	= shift;
	

	#===========================================
	# Traigo Tipos de contenedor
	#===========================================
	my $queryst="";
	$queryst.="SELECT DISTINCT type_code, ";
	$queryst.="  type_name		as type_desc ";
	$queryst.=" FROM cnt_containers_types ";
	
	my $queryarticulos	= Std::Query->new( $object->{'CONEXION'} );
	$queryarticulos->querymultiple($queryst);		
	my $arregloarticulos	= $queryarticulos->getfilas();		   
	my $cantarticulos   	= $queryarticulos->getcantfilas();

	my $combotipo= Std::ComboOpciones->new($campo_tipo, $tipo_selected); 

    for (my $x_articulos=0; $x_articulos<$cantarticulos; $x_articulos++)
	 {
		$combotipo->addopcion($arregloarticulos->[$x_articulos]{'type_code'},$arregloarticulos->[$x_articulos]{'type_desc'} );
	 }
	 
	return $combotipo;
}


sub armocomboCargaContenedor {
	my $object			= shift;
	my $campo_tipo		= shift;
	my $tipo_selected 	= shift;
	

	#===========================================
	# Traigo Tipos de contenedor
	#===========================================
	my $queryst="";
	$queryst.="SELECT DISTINCT cargo_code ";
	$queryst.=" FROM cnt_containers_cargo WHERE cargo_code <> 'N/I' ";
	
	my $queryarticulos	= Std::Query->new( $object->{'CONEXION'} );
	$queryarticulos->querymultiple($queryst);		
	my $arregloarticulos	= $queryarticulos->getfilas();		   
	my $cantarticulos   	= $queryarticulos->getcantfilas();

	my $combotipo= Std::ComboOpciones->new($campo_tipo, $tipo_selected); 

    for (my $x_articulos=0; $x_articulos<$cantarticulos; $x_articulos++)
	 {
		$combotipo->addopcion($arregloarticulos->[$x_articulos]{'cargo_code'},$arregloarticulos->[$x_articulos]{'cargo_code'});
	 }
	 
	return $combotipo;
}

1;
